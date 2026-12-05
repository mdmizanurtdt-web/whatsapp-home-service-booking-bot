// Reference version of the Google Apps Script used by the bot.
// Sheet > Extensions > Apps Script. After any edit: Deploy > Manage deployments > pencil > New version > Deploy.
// Keep the SECRET value private and identical to SECRET in config.py.

const SECRET = "put-a-long-random-string-here";
const SHEET_NAME = "Bookings";

function doPost(e) {
  const data = JSON.parse(e.postData.contents);
  if (data.secret !== SECRET) {
    return ContentService.createTextOutput("unauthorized");
  }
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
  sheet.appendRow([new Date(), data.phone, data.service, data.name, data.address, data.visit_time]);
  return ContentService.createTextOutput("ok");
}
