// 休憩通知：学習を始めてから BREAK_AFTER_MIN 分ごとに知らせる。
// テンプレートの data-start / data-break-after（と data-break-length）を読む。
(function () {
  var box = document.getElementById("study-active");
  if (!box) return;                                   // 学習中でなければ何もしない

  var breakAfter = parseInt(box.dataset.breakAfter, 10);
  var breakLength = parseInt(box.dataset.breakLength || "10", 10);
  var start = new Date(box.dataset.start.replace(" ", "T"));
  var elapsedEl = document.getElementById("elapsed");
  var banner = document.getElementById("break-banner");

  function elapsedSec() { return Math.max(0, Math.floor((Date.now() - start.getTime()) / 1000)); }
  function pad(n) { return (n < 10 ? "0" : "") + n; }

  // ページを開いた時点で過ぎている分は、知らせ済みとみなす（再読み込みで連続通知しない）
  var notified = Math.floor(elapsedSec() / 60 / breakAfter);

  if ("Notification" in window && Notification.permission === "default") {
    Notification.requestPermission();
  }

  function notify(minutes) {
    var msg = minutes + "分勉強しました。" + breakLength + "分ほど休憩しませんか？";
    if ("Notification" in window && Notification.permission === "granted") {
      new Notification("休憩のお知らせ", { body: msg });
    } else {                                           // 許可されていないときは画面の上に出す
      banner.textContent = msg;
      banner.style.display = "block";
    }
  }

  function tick() {
    var s = elapsedSec();
    elapsedEl.textContent = Math.floor(s / 3600) + ":" + pad(Math.floor(s / 60) % 60) + ":" + pad(s % 60);
    var n = Math.floor(s / 60 / breakAfter);
    if (n > notified) {
      notified = n;
      notify(n * breakAfter);
    }
  }
  tick();
  setInterval(tick, 1000);
})();
