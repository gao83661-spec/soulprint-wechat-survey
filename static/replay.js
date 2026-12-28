/* 本地回放页：把一份提交的答卷按章节、按题目顺序自动勾选一遍（只读） */
(function () {
  "use strict";

  var CFG = window.__REPLAY__;
  var appEl = document.getElementById("replay-app");
  if (!CFG || !appEl) return;

  var chapters = CFG.chapters || [];
  var answers = CFG.answers || {};
  var totalQuestions = 0;
  chapters.forEach(function (ch) { totalQuestions += (ch.questions || []).length; });

  var aborted = false;
  var paused = false;
  var finished = false;
  var played = 0;

  function esc(v) {
    return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function pad2(n) { n = String(n); return n.length < 2 ? "0" + n : n; }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  async function pauseGate() {
    while (paused && !aborted) await sleep(100);
  }

  function hasAnswer(q, v) {
    if (!q) return false;
    if (q.type === "scale") return typeof v === "number" && isFinite(v) && v >= 1 && v <= 5;
    if (q.type === "multi") return Array.isArray(v) && v.length > 0;
    return typeof v === "string" && v.trim().length > 0;
  }

  function who() { return CFG.submitterName || CFG.wechatNickname || "匿名朋友"; }

  function headerHtml() {
    var meta = [];
    meta.push('<span>第 <b>' + esc(CFG.attempt) + "</b> 次提交</span>");
    meta.push("<span>填写版本：<b>" + esc(CFG.label) + "</b> · " + esc(CFG.total) + " 题</span>");
    meta.push("<span>已答：<b>" + esc(CFG.answered) + "</b> / " + esc(CFG.total) + "</span>");
    meta.push("<span>提交时间：<b>" + esc(CFG.submittedAt) + "</b></span>");
    meta.push("<span>微信昵称：<b>" + esc(CFG.wechatNickname || "（无）") + "</b></span>");
    meta.push('<span class="mono">submitId：' + esc(CFG.submitId) + "</span>");
    return (
      '<section class="replay-header">' +
        '<div class="eyebrow">本地回放 · 只读</div>' +
        "<h1 class=\"serif\">" + esc(who()) + " 的答卷</h1>" +
        '<div class="replay-meta">' + meta.join("") + "</div>" +
        '<div class="replay-controls">' +
          '<button type="button" class="ghost-btn" id="replay-pause">暂停</button>' +
          '<button type="button" class="ghost-btn" id="replay-skip">跳过动画，直接看结果</button>' +
        "</div>" +
        '<div class="replay-progress"><i id="replay-progress-fill"></i></div>' +
        '<div class="replay-progress-text" id="replay-progress-text">准备回放…</div>' +
      "</section>"
    );
  }

  function renderQuestion(q, i) {
    var num = pad2(i + 1);
    var badge = q.required ? '<span class="badge-req">必答</span>' : "";
    var hint = q.hint ? '<p class="q-hint inline">' + esc(q.hint) + "</p>" : "";
    var control = "";
    if (q.type === "single" || q.type === "multi") {
      control = '<div class="options">' + (q.options || []).map(function (o) {
        return '<button type="button" class="opt" data-value="' + esc(o) + '" tabindex="-1">' +
          '<span class="mark' + (q.type === "multi" ? " check" : "") + '"></span>' +
          '<span class="opt-text">' + esc(o) + "</span></button>";
      }).join("") + "</div>";
    } else if (q.type === "scale") {
      var dots = [1, 2, 3, 4, 5].map(function (n) {
        return '<button type="button" class="scale-dot' + (n === 3 ? " mid" : "") + '" data-value="' + n +
          '" tabindex="-1" aria-label="' + n + '">' + n + "</button>";
      }).join("");
      control = '<div class="scale-block">' +
        '<div class="scale-labels"><span>' + esc(q.left) + "</span><span>" + esc(q.right) + "</span></div>" +
        '<div class="scale-track">' + dots + "</div>" +
        '<div class="scale-legend"><span>完全偏左</span><span>看情况</span><span>完全偏右</span></div>' +
        "</div>";
    } else {
      var maxlen = q.max_length || 400;
      var isOneLine = (q.rows || 3) <= 1;
      control = isOneLine
        ? '<input class="text-input" type="text" data-input="' + esc(q.id) + '" maxlength="' + maxlen +
          '" readonly placeholder="（未作答）">'
        : '<textarea class="text-input" data-input="' + esc(q.id) + '" maxlength="' + maxlen +
          '" rows="' + (q.rows || 4) + '" readonly placeholder="（未作答）"></textarea>';
    }
    return '<div class="q" data-qid="' + esc(q.id) + '">' +
      '<div class="q-title"><span class="qno">' + num + '</span><span class="qtext">' + esc(q.title) + badge + "</span></div>" +
      hint + control + "</div>";
  }

  function chapterHtml(index) {
    var ch = chapters[index] || { questions: [] };
    var list = (ch.questions || []).map(renderQuestion).join("");
    return '<div class="replay-readonly" id="replay-chapter">' +
      '<header class="chapter-head">' +
        '<div class="chapter-number" aria-hidden="true">' + esc(ch.no) + "</div>" +
        '<div class="chapter-head-copy">' +
          '<p class="eyebrow">CHAPTER ' + esc(ch.no) + " / " + pad2(chapters.length) + "</p>" +
          '<h1 class="serif chapter-title">' + esc(ch.title) + "</h1>" +
          '<p class="chapter-sub">' + esc(ch.subtitle || "") + "</p>" +
        "</div></header>" +
      '<div class="question-list">' + list + "</div></div>";
  }

  function applyAnswer(card, q, value) {
    var qid = q.id;
    if (q.type === "single") {
      var opts = card.querySelectorAll(".opt");
      for (var i = 0; i < opts.length; i++) {
        if (opts[i].getAttribute("data-value") === value) opts[i].classList.add("on");
      }
    } else if (q.type === "multi") {
      var set = Array.isArray(value) ? value : [];
      var opts2 = card.querySelectorAll(".opt");
      for (var j = 0; j < opts2.length; j++) {
        if (set.indexOf(opts2[j].getAttribute("data-value")) >= 0) opts2[j].classList.add("on");
      }
    } else if (q.type === "scale") {
      var dots = card.querySelectorAll(".scale-dot");
      for (var k = 0; k < dots.length; k++) {
        if (Number(dots[k].getAttribute("data-value")) === Number(value)) dots[k].classList.add("selected");
      }
    } else {
      var input = card.querySelector("[data-input='" + qid + "']");
      if (input) {
        input.value = String(value == null ? "" : value);
        input.removeAttribute("placeholder");
      }
    }
  }

  function setProgress(n, text) {
    var fill = document.getElementById("replay-progress-fill");
    var label = document.getElementById("replay-progress-text");
    if (fill) fill.style.width = (totalQuestions ? (n / totalQuestions) * 100 : 0) + "%";
    if (label) label.textContent = text || ("已回放 " + n + " / " + totalQuestions + " 题（自动勾选）");
  }

  function finalHtml() {
    return (
      '<section class="replay-final">' +
        '<div class="eyebrow">回放完成</div>' +
        "<h2 class=\"serif\">" + esc(who()) + " · 第 " + esc(CFG.attempt) + " 次提交</h2>" +
        "<p>已经按顺序展示完这份答卷里的 " + esc(CFG.answered) + " 个作答（共 " + esc(CFG.total) +
        " 题，至少要求 " + esc(CFG.minAnswers) + " 题）。</p>" +
        "<p>下一步可以把整份答卷直接带入本机人格拓印机：会跳到「最后检查」页，" +
        "你可以再改答案、选风格、用你已配置的模型生成人格提示词。</p>" +
        '<p class="tips">「在人格拓印机中打开」只在这台电脑有效：需要本机人格拓印机（127.0.0.1:8787）正在运行，' +
        "并且打过一次导入补丁（<code>python tools/patch_soulprint.py</code>）。</p>" +
        '<div class="actions">' +
          '<a class="primary-btn" href="' + esc(CFG.soulprintUrl) + '" target="_blank" rel="noopener">在人格拓印机中打开（带入答卷）</a>' +
          '<a class="ghost-btn" href="' + esc(CFG.answersDownload) + '">下载 SOULPRINT 答卷 JSON</a>' +
          '<a class="ghost-btn" href="' + esc(CFG.detailUrl) + '">回答详情 / 可读版</a>' +
          '<a class="ghost-btn" href="' + esc(CFG.inboxUrl) + '">返回收件箱</a>' +
          '<button type="button" class="ghost-btn" id="replay-again">重新播放</button>' +
        "</div>" +
      "</section>"
    );
  }

  function showFinal() {
    if (finished) return;
    finished = true;
    aborted = true;
    setProgress(CFG.answered, "回放完成 · 共 " + CFG.answered + " 个作答 / " + CFG.total + " 题");
    var chapterEl = document.getElementById("replay-chapter");
    if (chapterEl) {
      chapterEl.insertAdjacentHTML("afterend", finalHtml());
    } else {
      appEl.insertAdjacentHTML("beforeend", finalHtml());
    }
    var again = document.getElementById("replay-again");
    if (again) again.addEventListener("click", function () { location.reload(); });
  }

  function bindHeader() {
    var pauseBtn = document.getElementById("replay-pause");
    var skipBtn = document.getElementById("replay-skip");
    if (pauseBtn) pauseBtn.addEventListener("click", function () {
      if (finished) return;
      paused = !paused;
      pauseBtn.textContent = paused ? "继续" : "暂停";
      if (!paused) setProgress(played);
    });
    if (skipBtn) skipBtn.addEventListener("click", function () {
      if (finished) return;
      aborted = true;
      showFinal();
    });
  }

  async function play() {
    appEl.innerHTML = headerHtml() +
      '<div id="replay-body"><div class="replay-wait">准备开始回放…</div></div>';
    bindHeader();
    setProgress(0);

    for (var ci = 0; ci < chapters.length; ci++) {
      await pauseGate();
      if (aborted) return;
      var ch = chapters[ci];
      var body = document.getElementById("replay-body");
      body.innerHTML = chapterHtml(ci);
      await sleep(260);
      var cards = body.querySelectorAll(".q");
      for (var qi = 0; qi < cards.length; qi++) {
        await pauseGate();
        if (aborted) return;
        var card = cards[qi];
        var qid = card.getAttribute("data-qid");
        var q = null;
        for (var qq = 0; qq < (ch.questions || []).length; qq++) {
          if (ch.questions[qq].id === qid) { q = ch.questions[qq]; break; }
        }
        var value = answers[qid];
        if (!q || !hasAnswer(q, value)) continue;

        card.classList.add("replay-active");
        try { card.scrollIntoView({ block: "center", behavior: "auto" }); } catch (e) { card.scrollIntoView(); }
        await sleep(120);
        await pauseGate();
        if (aborted) return;
        applyAnswer(card, q, value);
        played += 1;
        setProgress(played);
        await sleep(70);
        card.classList.remove("replay-active");
        card.classList.add("replay-done");
        await sleep(30);
      }
    }
    await pauseGate();
    if (!aborted) showFinal();
  }

  if (!totalQuestions) {
    appEl.innerHTML = '<div class="form-error">没有可回放的题目。</div>';
    return;
  }
  play();
})();
