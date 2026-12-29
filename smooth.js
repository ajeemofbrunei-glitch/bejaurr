// Less work for the phone in every picture, with the same picture. Runs right after three.js and before the game. One switch: ?smooth=off plays without it, for comparing.
// 1. Things made in many copies (houses, trees, fences, lamps) were drawn wherever they stood, also behind the car, and a second time for the shadows: this three.js never asks whether they are in sight. Here each such set gets a ball round all its copies, and is left out when the ball is out of sight.
// 2. The place of all 6,000 things in the world was worked out again for every picture, though nearly all stand still. Here it is done only for those that moved.
window.BEJ_SMOOTH = (() => { const P = { on: new URLSearchParams(location.search).get('smooth') !== 'off' }, T = window.THREE; if (!P.on || !T) return P;
  // ---------- 1. sets of copies ----------
  const V = new T.Vector3(), M = new T.Matrix4(), B = new T.Box3(), S = new T.Sphere(), NONE = { none: true };
  // the ball round all copies. pad: room for what a set's shader moves or widens
  const own = new WeakMap(), one = g => { const p = g.attributes.position; let b = own.get(p); if (!b) { b = new T.Sphere(); new T.Box3().setFromBufferAttribute(p).getBoundingSphere(b); own.set(p, b); } return b; }; // of one copy, from its corners: some sets carry a ball of their own already, in other measures
  const wrap = im => { const A = im.instanceMatrix.array, n = A.length / 16, { center: c, radius: r } = one(im.geometry), pad = im.pad || 3; if (!(r >= 0) || !n) return null; const at = i => { M.fromArray(A, i * 16); const s = M.getMaxScaleOnAxis(); V.copy(c).applyMatrix4(M); return s * r; };
    B.makeEmpty(); let any = false; for (let i = 0; i < n; i++) { if (at(i) > 0) { B.expandByPoint(V); any = true; } } if (!any) return NONE; const b = new T.Sphere(); B.getCenter(b.center); let R = 0; for (let i = 0; i < n; i++) { const q = at(i); if (q > 0) R = Math.max(R, V.distanceTo(b.center) + q); } b.radius = R + pad; return b.radius < 1e7 ? b : null; };
  // sets whose copies move all the time (people, cars' parts) are drawn as before
  const ball = im => { const A = im.instanceMatrix, k = im.__ball; if (A.usage !== T.StaticDrawUsage) return null; if (k && k.a === A && k.v === A.version && k.g === im.geometry) return k.b; const moved = k ? k.moved + 1 : 0; im.__ball = { a: A, v: A.version, g: im.geometry, moved, b: moved > 6 ? null : wrap(im) }; return im.__ball.b; };
  Object.defineProperty(T.InstancedMesh.prototype, 'frustumCulled', { configurable: true, get() { return true; }, set() {} }); // three.js sets this to false for every such set
  const seen = T.Frustum.prototype.intersectsObject;
  T.Frustum.prototype.intersectsObject = function (o) { if (!o.isInstancedMesh) return seen.call(this, o); const b = o.ball || ball(o); return b === null ? true : b === NONE ? false : this.intersectsSphere(S.copy(b).applyMatrix4(o.matrixWorld)); };
  // ---------- 2. things that stand still ----------
  T.Object3D.prototype.updateMatrixWorld = function (force) {
    if (this.matrixAutoUpdate) { const p = this.position, q = this.quaternion, s = this.scale, k = this.__at || (this.__at = [NaN, 0, 0, 0, 0, 0, 0, 0, 0, 0, null]);
      if (k[0] !== p.x || k[1] !== p.y || k[2] !== p.z || k[3] !== q._x || k[4] !== q._y || k[5] !== q._z || k[6] !== q._w || k[7] !== s.x || k[8] !== s.y || k[9] !== s.z) { this.updateMatrix(); k[0] = p.x; k[1] = p.y; k[2] = p.z; k[3] = q._x; k[4] = q._y; k[5] = q._z; k[6] = q._w; k[7] = s.x; k[8] = s.y; k[9] = s.z; } }
    if (this.__in !== this.parent) { this.__in = this.parent; this.matrixWorldNeedsUpdate = true; } // it was put somewhere else
    if (this.matrixWorldNeedsUpdate || force) { if (this.parent === null) this.matrixWorld.copy(this.matrix); else this.matrixWorld.multiplyMatrices(this.parent.matrixWorld, this.matrix); this.matrixWorldNeedsUpdate = false; force = true; }
    const c = this.children; for (let i = 0, l = c.length; i < l; i++) { const o = c[i]; if (o.visible) o.updateMatrixWorld(force); else if (force) o.matrixWorldNeedsUpdate = true; } }; // what is hidden waits until it is shown
  // ---------- 3. small things far away ----------
  // how far a set of copies is worth drawing on a phone: a fence or a thin pole is less than one dot on the screen long before the haze hides it. Counted from the middle of its square of 1 km
  P.reach = im => { const g = im.geometry, A = im.instanceMatrix.array; if (!A.length) return Infinity; const d = new T.Box3().setFromBufferAttribute(g.attributes.position).getSize(new T.Vector3()); let sx = 0, sy = 0, sz = 0; const n = A.length / 16, st = Math.max(1, Math.floor(n / 60)); for (let i = 0; i < n; i += st) { const o = i * 16; sx = Math.max(sx, Math.hypot(A[o], A[o + 1], A[o + 2])); sy = Math.max(sy, Math.hypot(A[o + 4], A[o + 5], A[o + 6])); sz = Math.max(sz, Math.hypot(A[o + 8], A[o + 9], A[o + 10])); }
    const mid = [d.x * sx, d.y * sy, d.z * sz].sort((a, b) => a - b)[1]; return mid <= .5 ? 1700 : mid <= 1.6 ? 2200 : Infinity; };
  return P; })();
