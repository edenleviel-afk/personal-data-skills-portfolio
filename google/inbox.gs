// Receives messages and view counts from the dashboard, and stores them in this Google Sheet.
// Setup: run setup() once, then deploy as a web app (Execute as: Me, Who has access: Anyone).

const SHEETS = {
  Messages: ['Time', 'Name', 'Email', 'Phone', 'Job link', 'Message', 'Source'],
  Views: ['Time', 'Visit', 'Source', 'Language', 'Item'],
};

function setup() {
  const book = SpreadsheetApp.getActive();
  Object.keys(SHEETS).forEach(name => {
    if (book.getSheetByName(name)) return;
    const sheet = book.insertSheet(name);
    sheet.appendRow(SHEETS[name]);
    sheet.setFrozenRows(1);
  });
  if (!book.getSheetByName('Summary')) {
    // Visits opened with ?src=me are the owner's own, so they are left out.
    const views = 'FILTER({INT(Views!A2:A), Views!B2:E}, Views!A2:A<>"", Views!C2:C<>"me")';
    const count = column =>
      `=IFERROR(QUERY(UNIQUE(QUERY(${views}, "select Col${column}, Col2", 0)), "select Col1, count(Col2) group by Col1 order by count(Col2) desc label count(Col2) ''", 0), "")`;
    const sheet = book.insertSheet('Summary', 0);
    sheet.getRange('A1:H1').setValues([['Day', 'Visits', '', 'Source', 'Visits', '', 'Opened', 'Visits']]).setFontWeight('bold');
    sheet.getRange('A2').setFormula(count(1).replace('order by count(Col2) desc', 'order by Col1 desc'));
    sheet.getRange('D2').setFormula(count(3));
    sheet.getRange('G2').setFormula(count(5));
    sheet.getRange('A2:A').setNumberFormat('dd/mm/yyyy');
  }
}

// A leading apostrophe stores the value as text, so nothing a visitor types can run as a formula.
function text(value, length) {
  return "'" + String(value || '').slice(0, length);
}

// View counts only ever hold short codes, such as 'linkedin' or 'project: w_pdf'.
function code(value) {
  return String(value || '').replace(/[^\w: -]/g, '').replace(/^\W+/, '').slice(0, 60);
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(15000);
  try {
    const data = JSON.parse(e.postData.contents);
    const book = SpreadsheetApp.getActive();
    if (data.kind === 'view') {
      book.getSheetByName('Views').appendRow([
        new Date(), code(data.visit), code(data.source), code(data.lang), code(data.item),
      ]);
    } else if (data.kind === 'message') {
      book.getSheetByName('Messages').appendRow([
        new Date(), text(data.name, 100), text(data.email, 200), text(data.phone, 30),
        text(data.link, 500), text(data.message, 3000), text(data.source, 30),
      ]);
      // The message is already saved, so a mail problem must not make the visitor send it again.
      try {
        notify(data);
      } catch (error) {
        console.error(error);
      }
    } else {
      return reply(false);
    }
    return reply(true);
  } catch (error) {
    console.error(error);
    return reply(false);
  } finally {
    lock.releaseLock();
  }
}

function notify(data) {
  const line = value => String(value || '-').slice(0, 500);
  MailApp.sendEmail({
    to: Session.getEffectiveUser().getEmail(),
    subject: 'פנייה חדשה מהדשבורד: ' + line(data.name).replace(/\s+/g, ' ').slice(0, 80),
    body: [
      'שם: ' + line(data.name), 'מייל: ' + line(data.email), 'טלפון: ' + line(data.phone),
      'קישור למשרה: ' + line(data.link), 'מקור: ' + line(data.source), '', String(data.message || '').slice(0, 3000),
    ].join('\n'),
  });
}

function reply(ok) {
  return ContentService.createTextOutput(JSON.stringify({ ok: ok })).setMimeType(ContentService.MimeType.JSON);
}
