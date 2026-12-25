/* Unpacks raw DEFLATE data in plain JavaScript (RFC 1951), for older browsers without DecompressionStream. */
var INFLATE = (function () {
  var LB = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], LX = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
  var DB = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577], DX = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13];
  var ORD = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
  function table(len) { // full lookup table of 15 bits: value << 4 | length
    var cnt = new Uint16Array(16), next = new Uint16Array(16), i, c = 0, max = 0;
    for (i = 0; i < len.length; i++) if (len[i]) { cnt[len[i]]++; if (len[i] > max) max = len[i]; }
    for (i = 1; i <= 15; i++) { c = (c + cnt[i - 1]) << 1; next[i] = c; } if (!max) max = 1;
    var t = new Uint16Array(1 << max);
    for (i = 0; i < len.length; i++) if (len[i]) { var l = len[i], v = next[l]++, r = 0; for (var k = 0; k < l; k++) r |= ((v >> k) & 1) << (l - 1 - k); for (; r < t.length; r += 1 << l) t[r] = i << 4 | l; }
    return { t: t, m: (1 << max) - 1 };
  }
  var FL, FD;
  return function (src) {
    var out = new Uint8Array(src.length * 5 + 1024), o = 0, p = 0, bit = 0, n = 0, last;
    function need(k) { while (n < k) { bit |= (src[p++] || 0) << n; n += 8; } }
    function get(k) { if (!k) return 0; need(k); var v = bit & ((1 << k) - 1); bit >>>= k; n -= k; return v; }
    function sym(T) { need(15); var e = T.t[bit & T.m], l = e & 15; if (!l) throw new Error('bad data'); bit >>>= l; n -= l; return e >> 4; }
    function room(k) { if (o + k > out.length) { var b = new Uint8Array(Math.max(out.length * 2, o + k)); b.set(out); out = b; } }
    do {
      last = get(1); var type = get(2), L, D, i;
      if (type === 0) { p -= n >> 3; bit = 0; n = 0; var len = src[p] | src[p + 1] << 8; p += 4; room(len); out.set(src.subarray(p, p + len), o); o += len; p += len; continue; }
      if (type === 1) { if (!FL) { var a = []; for (i = 0; i < 288; i++) a.push(i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8); FL = table(a); FD = table(new Array(30).fill(5)); } L = FL; D = FD; }
      else if (type === 2) {
        var hl = get(5) + 257, hd = get(5) + 1, hc = get(4) + 4, cl = new Array(19).fill(0); for (i = 0; i < hc; i++) cl[ORD[i]] = get(3);
        var C = table(cl), ls = []; while (ls.length < hl + hd) { var s = sym(C), r = 1, v = s; if (s === 16) { r = 3 + get(2); v = ls[ls.length - 1]; } else if (s === 17) { r = 3 + get(3); v = 0; } else if (s === 18) { r = 11 + get(7); v = 0; } while (r--) ls.push(v); }
        L = table(ls.slice(0, hl)); D = table(ls.slice(hl));
      } else throw new Error('bad data');
      for (;;) {
        var c = sym(L); if (c === 256) break; room(260);
        if (c < 256) { out[o++] = c; continue; }
        c -= 257; var ln = LB[c] + get(LX[c]), d = sym(D), dist = DB[d] + get(DX[d]);
        for (i = 0; i < ln; i++, o++) out[o] = out[o - dist];
      }
    } while (!last);
    return out.subarray(0, o);
  };
})();
