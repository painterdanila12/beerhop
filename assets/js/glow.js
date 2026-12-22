// Жидкий свет: ленты по кривым Безье, один общий WebGL-контекст на все холсты.
(function () {
  var els = [].slice.call(document.querySelectorAll('canvas[data-glow]'));
  if (!els.length) return;
  var N = 48, gc = document.createElement('canvas');
  var gl = gc.getContext('webgl', { premultipliedAlpha: true, preserveDrawingBuffer: true });
  if (!gl) return;
  var fs = 'precision highp float;uniform vec2 R;uniform vec4 P[48];uniform float S;' +
    'float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}' +
    'vec3 ramp(float v){vec3 c=mix(vec3(0.),vec3(.17,.08,0.),smoothstep(0.,.2,v));' +
    'c=mix(c,vec3(.74,.37,0.),smoothstep(.15,.45,v));c=mix(c,vec3(1.,.74,0.),smoothstep(.4,.66,v));' +
    'c=mix(c,vec3(1.,.85,.06),smoothstep(.62,.85,v));return mix(c,vec3(1.,.96,.7),smoothstep(.9,1.4,v));}' +
    'void main(){vec2 p=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y)/S;float f=0.,g=0.;' +
    'for(int i=0;i<48;i++){vec4 q=P[i];vec2 d=p-q.xy;float r=q.z;f+=q.w*exp(-dot(d,d)/(r*r));' +
    'd-=vec2(-.55,-.35)*r;g+=q.w*exp(-dot(d,d)/(r*r*6.));}' +
    'float v=smoothstep(.1,1.05,f)*.84+max(f-1.02,0.)*1.1+g*.1;' +
    'vec3 c=ramp(v)+(h(gl_FragCoord.xy)-.5)*.012;c=max(c,0.);' +
    'gl_FragColor=vec4(c,clamp(max(c.r,max(c.g,c.b)),0.,1.));}';
  function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }
  var pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'));
  gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs));
  gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
  gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'a'); gl.vertexAttribPointer(gl.getAttribLocation(pr, 'a'), 2, gl.FLOAT, false, 0, 0);
  var uR = gl.getUniformLocation(pr, 'R'), uP = gl.getUniformLocation(pr, 'P'), uS = gl.getUniformLocation(pr, 'S');

  var items = els.map(function (el) {
    return { el: el, ctx: el.getContext('2d'), rib: JSON.parse(el.dataset.glow), small: el.dataset.glowS && JSON.parse(el.dataset.glowS), on: true };
  });
  function draw(it, t) {
    var w = it.el.clientWidth, h = it.el.clientHeight;
    if (!w || !h) return;
    var k = Math.min(1 / 3, 480 / Math.max(w, h)), W = Math.max(2, Math.round(w * k)), H = Math.max(2, Math.round(h * k));
    if (it.el.width !== W || it.el.height !== H) { it.el.width = W; it.el.height = H; }
    if (gc.width !== W || gc.height !== H) { gc.width = W; gc.height = H; }
    var S = Math.min(W, H), ax = W / S, ay = H / S, a = new Float32Array(N * 4);
    var rib = it.small && w <= 1080 ? it.small : it.rib, per = Math.floor(N / rib.length);
    rib.forEach(function (b, n) {
      var p = b.p.map(function (v, i) { // опорные точки медленно плавают
        return (v + (b.m || .035) * Math.sin(t * (.21 + .05 * (i % 3)) + i * 1.9 + n * 2.3)) * (i % 2 ? ay : ax);
      }), px, py;
      for (var i = 0; i < per; i++) {
        var u = i / (per - 1), q = 1 - u, c0 = q * q * q, c1 = 3 * q * q * u, c2 = 3 * q * u * u, c3 = u * u * u;
        var x = c0 * p[0] + c1 * p[2] + c2 * p[4] + c3 * p[6], y = c0 * p[1] + c1 * p[3] + c2 * p[5] + c3 * p[7];
        var r = (b.r[0] * q + b.r[1] * u) * (1 + .14 * Math.sin(u * 5 + t * .4 + n));
        var st = i ? Math.hypot(x - px, y - py) : 0, j = (n * per + i) * 4;
        a[j] = x; a[j + 1] = y; a[j + 2] = r;
        a[j + 3] = (b.b || 1) * st / (r * 1.772) * (1 + .22 * Math.sin(u * 4.2 - t * .5 + n * 2));
        px = x; py = y;
      }
    });
    gl.viewport(0, 0, W, H); gl.uniform2f(uR, W, H); gl.uniform1f(uS, S); gl.uniform4fv(uP, a);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    it.ctx.clearRect(0, 0, W, H); it.ctx.drawImage(gc, 0, 0);
  }
  function all(t) { items.forEach(function (it) { if (it.on) draw(it, t); }); }
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches, last = 0;
  items.forEach(function (it) { draw(it, 0); });
  window.addEventListener('resize', function () { items.forEach(function (it) { draw(it, last / 1000); }); });
  if (still) return;
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { items.forEach(function (it) { if (it.el === e.target) it.on = e.isIntersecting; }); });
    });
    els.forEach(function (e) { io.observe(e); });
  }
  (function loop(ms) { if (ms - last > 32) { last = ms; all(ms / 1000); } requestAnimationFrame(loop); })(0);
})();
