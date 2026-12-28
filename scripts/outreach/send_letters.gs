/**
 * Sends approved permission letters from a private Google Sheet. No AI is used here.
 * Put this in the sheet: Extensions > Apps Script. Sheets:
 *   "queue":    email | name | work | personal (one or two sentences) | approve | status
 *   "template": A1 subject, A2 body. Placeholders: {name} {work} {personal}
 * Only rows with approve = yes and an empty status are sent. Run preview() first, then send().
 * Contacts stay in the sheet and never go into the public repository.
 */
var DAILY_CAP = 20;
var NO_SEND_DATES = [];   // Yom Tov and other days to skip, as 'yyyy-MM-dd'. Fill in: the script does not know the calendar.
var FOOTER = '\n\nThis letter was written and sent by an AI assistant. Important replies are passed to the owner.';

function preview() { run_(false); }
function send() { run_(true); }

function allowedNow_(now) {
  var day = Utilities.formatDate(now, 'Asia/Jerusalem', 'u');        // 1 = Monday ... 7 = Sunday
  var date = Utilities.formatDate(now, 'Asia/Jerusalem', 'yyyy-MM-dd');
  return ['7', '1', '2', '3', '4'].indexOf(day) > -1 && NO_SEND_DATES.indexOf(date) === -1;   // Sunday to Thursday
}

function run_(really) {
  if (really && !allowedNow_(new Date())) { Logger.log('Not a sending day. Nothing sent.'); return; }
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) return;
  var book = SpreadsheetApp.getActive();
  var queue = book.getSheetByName('queue');
  var t = book.getSheetByName('template').getRange('A1:A2').getValues();
  var rows = queue.getDataRange().getValues();
  var head = rows.shift().map(function (h) { return String(h).trim().toLowerCase(); });
  var col = {};
  ['email', 'name', 'work', 'personal', 'approve', 'status'].forEach(function (k) {
    col[k] = head.indexOf(k);
    if (col[k] < 0) throw new Error('missing column: ' + k);
  });
  var written = {};
  rows.forEach(function (r) { if (r[col.status]) written[String(r[col.email]).trim().toLowerCase()] = true; });
  var count = 0;
  for (var i = 0; i < rows.length && count < DAILY_CAP; i++) {
    var r = rows[i];
    var email = String(r[col.email]).trim();
    if (String(r[col.approve]).trim().toLowerCase() !== 'yes' || r[col.status] || !email || written[email.toLowerCase()]) continue;
    var fill = function (s) {
      return String(s).replace(/\{(name|work|personal)\}/g, function (m, k) { return String(r[col[k]]).trim(); });
    };
    if (!r[col.name] || !r[col.work]) { Logger.log('row ' + (i + 2) + ': name or work is empty, skipped'); continue; }
    var subject = fill(t[0][0]);
    var body = fill(t[1][0]) + FOOTER;
    if (really) {
      var cell = queue.getRange(i + 2, col.status + 1);
      cell.setValue('sending');                // if the script stops here, the row is not sent twice
      SpreadsheetApp.flush();
      GmailApp.sendEmail(email, subject, body);
      cell.setValue('sent ' + new Date().toISOString());
    } else {
      Logger.log('TO ' + email + '\n' + subject + '\n' + body);
    }
    written[email.toLowerCase()] = true;
    count++;
  }
  Logger.log((really ? 'sent: ' : 'would send: ') + count);
}
