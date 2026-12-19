function handler(event) {
  var r = event.request;
  var host = (r.headers.host && r.headers.host.value) || '';
  // www → 루트 도메인
  if (host === 'www.fidgetblade.com') {
    var qs = Object.keys(r.querystring).map(function (k) { var v = r.querystring[k]; return v.value ? k + '=' + v.value : k; }).join('&');
    return { statusCode: 301, statusDescription: 'Moved', headers: { location: { value: 'https://fidgetblade.com' + r.uri + (qs ? '?' + qs : '') } } };
  }
  // 확장자 없는 경로(/privacy)는 /privacy/ 로 301 — 상대 링크가 맞게 풀리고, GitHub Pages 가 github.io 로 보내지 않게
  var last = r.uri.split('/').pop();
  if (!r.uri.endsWith('/') && last.indexOf('.') < 0) {
    var q = Object.keys(r.querystring).map(function (k) { var v = r.querystring[k]; return v.value ? k + '=' + v.value : k; }).join('&');
    return { statusCode: 301, statusDescription: 'Moved', headers: { location: { value: r.uri + '/' + (q ? '?' + q : '') } } };
  }
  if (r.uri.endsWith('/')) r.uri += 'index.html';
  return r;
}
