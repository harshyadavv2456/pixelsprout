/**
 * Pixelsprout SEO data feed. Lives inside a PRIVATE Google Sheet and refreshes it every morning with
 * Search Console, GA4 and (optional) Bing numbers. Read-only access; nothing is published anywhere.
 * Setup clicks: seo/data-feed/SETUP.md. No keys belong in this file: they go in Script Properties.
 */
const P = PropertiesService.getScriptProperties();
const SITE = P.getProperty('GSC_SITE') || 'sc-domain:playpixelsprout.com'; // or https://www.playpixelsprout.com/
const day = n => Utilities.formatDate(new Date(Date.now() - n * 864e5), 'UTC', 'yyyy-MM-dd');

function refresh() {
  const jobs = { gsc: gsc, ga4: ga4, bing: bing };
  const log = Object.keys(jobs).map(k => {
    try { return [k, jobs[k]() || 'ok']; } catch (e) { return [k, 'FAILED: ' + String(e.message).slice(0, 300)]; }
  });
  put('status', ['source', 'result'], log.concat([['refreshed_utc', new Date().toISOString()]]));
}

/** Run once by hand: does a first refresh and sets the 6 AM daily trigger. */
function setup() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('refresh').timeBased().everyDays(1).atHour(6).create();
  refresh();
}

function gsc() {
  // Search Console data is about 2-3 days behind.
  const ask = (dims, from, to, limit) => (api('https://searchconsole.googleapis.com/webmasters/v3/sites/' +
    encodeURIComponent(SITE) + '/searchAnalytics/query',
    { startDate: day(from), endDate: day(to), dimensions: dims, rowLimit: limit, dataState: 'final' }).rows || [])
    .map(r => r.keys.concat([r.clicks, r.impressions, +(r.ctr * 100).toFixed(2), +r.position.toFixed(1)]));
  const cols = ['clicks', 'impressions', 'ctr_pct', 'position'];
  put('gsc_daily', ['date'].concat(cols), ask(['date'], 90, 3, 100));
  put('gsc_pages_28d', ['page'].concat(cols), ask(['page'], 30, 3, 5000));
  put('gsc_pages_prev28d', ['page'].concat(cols), ask(['page'], 58, 31, 5000));
  put('gsc_queries_28d', ['query', 'page'].concat(cols), ask(['query', 'page'], 30, 3, 5000));
}

function ga4() {
  const id = P.getProperty('GA4_PROPERTY_ID');
  if (!id) return 'skipped: no GA4_PROPERTY_ID';
  const ask = (dims, mets, from, to, limit) => (api('https://analyticsdata.googleapis.com/v1beta/properties/' + id + ':runReport', {
    dateRanges: [{ startDate: day(from), endDate: day(to) }], dimensions: dims.map(name => ({ name })), metrics: mets.map(name => ({ name })),
    orderBys: [{ metric: { metricName: mets[0] }, desc: true }], limit: limit }).rows || [])
    .map(r => r.dimensionValues.concat(r.metricValues).map(v => v.value));
  const m = ['sessions', 'engagedSessions', 'userEngagementDuration', 'screenPageViews'];
  put('ga_daily_channel', ['date', 'channel'].concat(m), ask(['date', 'sessionDefaultChannelGroup'], m, 60, 1, 1000));
  put('ga_sources_28d', ['source'].concat(m), ask(['sessionSource'], m, 28, 1, 200));
  put('ga_landing_28d', ['landing_page', 'source'].concat(m), ask(['landingPage', 'sessionSource'], m, 28, 1, 3000));
  put('ga_landing_prev28d', ['landing_page', 'source'].concat(m), ask(['landingPage', 'sessionSource'], m, 56, 29, 3000));
}

function bing() {
  const key = P.getProperty('BING_API_KEY');
  if (!key) return 'skipped: no BING_API_KEY';
  const get = f => JSON.parse(UrlFetchApp.fetch('https://ssl.bing.com/webmaster/api.svc/json/' + f + '?siteUrl=' +
    encodeURIComponent('https://www.playpixelsprout.com/') + '&apikey=' + encodeURIComponent(key)).getContentText()).d || [];
  const when = s => new Date(+String(s).replace(/\D+(\d+).*/, '$1')).toISOString().slice(0, 10);
  const row = r => [when(r.Date), r.Query, r.Clicks, r.Impressions, r.AvgImpressionPosition];
  put('bing_queries', ['date', 'query', 'clicks', 'impressions', 'position'], get('GetQueryStats').map(row));
  put('bing_pages', ['date', 'page', 'clicks', 'impressions', 'position'], get('GetPageStats').map(row));
}

function api(url, body) {
  const r = UrlFetchApp.fetch(url, { method: 'post', contentType: 'application/json', payload: JSON.stringify(body),
    headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() }, muteHttpExceptions: true });
  if (r.getResponseCode() !== 200) throw new Error(r.getResponseCode() + ' ' + r.getContentText());
  return JSON.parse(r.getContentText());
}

function put(name, header, rows) {
  const ss = SpreadsheetApp.getActive();
  const sh = ss.getSheetByName(name) || ss.insertSheet(name);
  sh.clearContents();
  // A leading = + - @ in a search query must stay text, not become a formula.
  const safe = v => (typeof v === 'string' && /^[=+\-@]/.test(v) ? "'" + v : v);
  const all = [header].concat(rows.map(r => r.map(safe)));
  sh.getRange(1, 1, all.length, header.length).setValues(all);
}
