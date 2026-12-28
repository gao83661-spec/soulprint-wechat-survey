/* 人格拓印机 · 问卷填写（速写版 52 题 / 深描版 204 题）
 * - 本地草稿：localStorage，刷新 / 误关浏览器可恢复
 * - submitId：每次提交唯一；重试同一 submitId 会被服务端忽略（不重复落盘）
 * - 同一微信可重复提交，每次保留为第 N 次
 * - 流程：章节作答 → 检查答卷 → 提交（进入确认页）→ 确认上传
 */
(function () {
  "use strict";

  var SURVEY = window.__SURVEY__;
  var appEl = document.getElementById("survey-app");
  if (!SURVEY || !appEl) return;

  var chapters = SURVEY.chapters || [];
  var all = [];
  var qmap = {};
  var qchapter = {};
  chapters.forEach(function (ch, ci) {
    (ch.questions || []).forEach(function (q) {
      all.push(q);
      qmap[q.id] = q;
      qchapter[q.id] = ci;
    });
  });

  var prevBtn = document.getElementById("prev-btn");
  var nextBtn = document.getElementById("next-btn");
  var answeredEl = document.getElementById("answered");
  var barEl = document.getElementById("progressbar");
  var toastEl = document.getElementById("toast");
  var toastTimer = null;

  var state = {
    mode: "chapter", // chapter | review | confirm
    index: 0,
    answers: {},
    submitterName: SURVEY.default_submitter_name || "",
    submitId: "",
    submitting: false,
    serverError: ""
  };

  var DRAFT_KEY = "soulprint-draft:v2:" + (SURVEY.rid || "") + ":" + SURVEY.version;
  var PREVIOUS_ATTEMPTS = Number(SURVEY.previous_attempts) || 0;

  function esc(v) {
    return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function pad2(n) {
    n = String(n);
    return n.length < 2 ? "0" + n : n;
  }

  function clampIndex(i) {
    return Math.max(0, Math.min(Number(i) || 0, chapters.length - 1));
  }

  function scrollTop() {
    try { window.scrollTo({ top: 0, behavior: "smooth" }); } catch (e) { window.scrollTo(0, 0); }
  }

  function newSubmitId() {
    try {
      if (window.crypto && typeof window.crypto.randomUUID === "function") return window.crypto.randomUUID();
    } catch (e) { /* ignore */ }
    return "s-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 12);
  }

  function toast(text) {
    if (!toastEl) return;
    toastEl.textContent = text;
    toastEl.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.hidden = true; }, 2400);
  }

  function hasAnswer(q, v) {
    if (!q) return false;
    if (q.type === "scale") return typeof v === "number" && isFinite(v) && v >= 1 && v <= 5;
    if (q.type === "multi") {
      return Array.isArray(v) && v.some(function (x) { return typeof x === "string" && x.trim(); });
    }
    return typeof v === "string" && v.trim().length > 0;
  }

  function answeredCount() {
    var n = 0;
    all.forEach(function (q) { if (hasAnswer(q, state.answers[q.id])) n++; });
    return n;
  }

  function totalChars() {
    var c = 0;
    all.forEach(function (q) {
      var v = state.answers[q.id];
      if (typeof v === "string") c += v.trim().length;
      else if (Array.isArray(v)) c += v.join("").length;
    });
    return c;
  }

  function validation() {
    var errors = [];
    var nameQ = qmap.name;
    if (nameQ && !hasAnswer(nameQ, state.answers.name)) {
      errors.push({
        chapter: qchapter.name || 0,
        text: "还差一个称呼：请回到第 01 章填写「别人平时怎么叫你」。"
      });
    }
    all.forEach(function (q) {
      if (q.required && q.id !== "name" && !hasAnswer(q, state.answers[q.id])) {
        errors.push({ chapter: qchapter[q.id] || 0, text: q.title });
      }
    });
    var min = Number(SURVEY.min_answers) || 0;
    var n = answeredCount();
    if (n < min) {
      errors.push({
        chapter: 0,
        text: "再多选几题吧：至少完成 " + min + " 道（当前 " + n + " 道）。全部是点选，很快的。"
      });
    }
    return { ok: errors.length === 0, errors: errors, answered: n, total: all.length };
  }

  function loadDraft() {
    try {
      var raw = localStorage.getItem(DRAFT_KEY);
      if (!raw) return;
      var d = JSON.parse(raw);
      if (d && d.answers && typeof d.answers === "object") {
        Object.keys(d.answers).forEach(function (k) {
          if (qmap[k]) state.answers[k] = d.answers[k];
        });
      }
      if (typeof d.index === "number") state.index = clampIndex(d.index);
      if (typeof d.submitterName === "string") state.submitterName = d.submitterName;
      if (typeof d.submitId === "string" && /^[A-Za-z0-9_-]{8,64}$/.test(d.submitId)) state.submitId = d.submitId;
    } catch (e) { /* ignore */ }
  }

  function saveDraft() {
    try {
      if (!state.submitId) state.submitId = newSubmitId();
      localStorage.setItem(DRAFT_KEY, JSON.stringify({
        answers: state.answers,
        index: state.index,
        submitterName: state.submitterName,
        submitId: state.submitId
      }));
    } catch (e) { /* ignore quota / privacy mode */ }
  }

  function clearDraft() {
    try { localStorage.removeItem(DRAFT_KEY); } catch (e) { /* ignore */ }
  }

  function resetEverything() {
    state.mode = "chapter";
    state.index = 0;
    state.answers = {};
    state.submitterName = SURVEY.default_submitter_name || "";
    state.submitId = newSubmitId();
    state.submitting = false;
    state.serverError = "";
    clearDraft();
    render();
    scrollTop();
  }

  // ------------------------------------------------------------------ render
  function renderSubmitterCard() {
    var note = "";
    if (PREVIOUS_ATTEMPTS > 0) {
      note = '<div class="attempt-note">你已经提交过 ' + PREVIOUS_ATTEMPTS +
        " 次；这次提交会保存为第 " + (PREVIOUS_ATTEMPTS + 1) +
        " 次，不会覆盖之前的记录。</div>";
    }
    return (
      '<section class="submitter-card">' +
        '<div class="submitter-head">' +
          '<span class="eyebrow">提交人（选填）</span>' +
          '<button type="button" class="link-btn" data-action="clear-draft">清空本地草稿</button>' +
        "</div>" +
        '<input class="text-input" type="text" data-field="submitterName" maxlength="40" autocomplete="off" ' +
          'placeholder="微信名 / 真实姓名（不填也可以）" value="' + esc(state.submitterName) + '">' +
        '<p class="tips">方便发起人知道这份答卷是谁交的。若已通过微信授权，微信昵称也会一起带上。</p>' +
        note +
      "</section>"
    );
  }

  function renderQuestion(q, i) {
    var value = state.answers[q.id];
    var num = pad2(i + 1);
    var badge = q.required ? '<span class="badge-req">必答</span>' : "";
    var hint = q.hint ? '<p class="q-hint inline">' + esc(q.hint) + "</p>" : "";
    var control = "";

    if (q.type === "single") {
      control = '<div class="options">' + (q.options || []).map(function (o) {
        var sel = value === o;
        return '<button type="button" class="opt' + (sel ? " on" : "") + '" data-action="pick" data-kind="single" ' +
          'data-qid="' + esc(q.id) + '" data-value="' + esc(o) + '" role="radio" aria-checked="' + (sel ? "true" : "false") + '">' +
          '<span class="mark"></span><span class="opt-text">' + esc(o) + "</span></button>";
      }).join("") + "</div>";
    } else if (q.type === "multi") {
      var arr = Array.isArray(value) ? value : [];
      control = '<div class="options">' + (q.options || []).map(function (o) {
        var sel = arr.indexOf(o) >= 0;
        return '<button type="button" class="opt' + (sel ? " on" : "") + '" data-action="pick" data-kind="multi" ' +
          'data-qid="' + esc(q.id) + '" data-value="' + esc(o) + '" aria-pressed="' + (sel ? "true" : "false") + '">' +
          '<span class="mark check"></span><span class="opt-text">' + esc(o) + "</span></button>";
      }).join("") + "</div>" +
        '<div class="select-meter" id="count-' + esc(q.id) + '">已选 ' + arr.length + " / " + esc(q.max_select) + "</div>";
    } else if (q.type === "scale") {
      var dots = [1, 2, 3, 4, 5].map(function (n) {
        var sel = value === n;
        var label = n === 1 ? "完全偏向：" + q.left : n === 2 ? "偏向：" + q.left :
          n === 3 ? "两边差不多，看情况" : n === 4 ? "偏向：" + q.right : "完全偏向：" + q.right;
        return '<button type="button" class="scale-dot' + (sel ? " selected" : "") + (n === 3 ? " mid" : "") + '" ' +
          'data-action="pick" data-kind="scale" data-qid="' + esc(q.id) + '" data-value="' + n + '" role="radio" ' +
          'aria-checked="' + (sel ? "true" : "false") + '" aria-label="' + esc(label) + '" title="' + esc(label) + '">' + n + "</button>";
      }).join("");
      control = '<div class="scale-block">' +
        '<div class="scale-labels"><span>' + esc(q.left) + "</span><span>" + esc(q.right) + "</span></div>" +
        '<div class="scale-track" role="radiogroup" aria-label="' + esc(q.title) + '">' + dots + "</div>" +
        '<div class="scale-legend"><span>完全偏左</span><span>看情况</span><span>完全偏右</span></div>' +
        "</div>";
    } else {
      var maxlen = q.max_length || 400;
      var text = typeof value === "string" ? value : "";
      if ((q.rows || 3) <= 1) {
        control = '<input class="text-input" type="text" data-input="' + esc(q.id) + '" maxlength="' + maxlen + '" ' +
          'value="' + esc(text) + '" placeholder="' + esc(q.placeholder || "") + '" autocomplete="off">';
      } else {
        control = '<textarea class="text-input" data-input="' + esc(q.id) + '" maxlength="' + maxlen + '" rows="' +
          (q.rows || 4) + '" placeholder="' + esc(q.placeholder || "") + '">' + esc(text) + "</textarea>";
      }
    }

    return '<div class="q" id="q-' + esc(q.id) + '" data-qid="' + esc(q.id) + '">' +
      '<div class="q-title"><span class="qno">' + num + '</span><span class="qtext">' + esc(q.title) + badge + "</span></div>" +
      hint + control + "</div>";
  }

  function renderTabs(activeIndex) {
    return '<nav class="chapter-tabs" aria-label="章节">' + chapters.map(function (ch, i) {
      return '<button type="button" class="chapter-tab' + (i === activeIndex ? " active" : "") +
        '" data-action="goto" data-index="' + i + '">' + esc(ch.no) + " " + esc(ch.title) + "</button>";
    }).join("") + "</nav>";
  }

  function chapterCounts(ch) {
    var n = 0;
    (ch.questions || []).forEach(function (q) { if (hasAnswer(q, state.answers[q.id])) n++; });
    return n + " / " + (ch.questions || []).length;
  }

  function renderChapter() {
    var ch = chapters[state.index] || { questions: [] };
    var qs = (ch.questions || []).map(renderQuestion).join("");
    return renderTabs(state.index) +
      '<header class="chapter-head">' +
        '<div class="chapter-number" aria-hidden="true">' + esc(ch.no) + "</div>" +
        '<div class="chapter-head-copy">' +
          '<p class="eyebrow">CHAPTER ' + esc(ch.no) + " / " + pad2(chapters.length) + "</p>" +
          '<h1 class="serif chapter-title">' + esc(ch.title) + "</h1>" +
          '<p class="chapter-sub">' + esc(ch.subtitle || "") + "</p>" +
        "</div></header>" +
      '<div class="question-list">' + qs + "</div>";
  }

  function renderReview() {
    var v = validation();
    var min = Number(SURVEY.min_answers) || 0;
    var stats = '<div class="stats review-stats">' +
      '<div class="stat"><div class="k">已答</div><div class="v">' + v.answered +
      '<span class="small-v"> / ' + v.total + "</span></div></div>" +
      '<div class="stat"><div class="k">提交要求</div><div class="v">' + min +
      '<span class="small-v"> 道起</span></div></div>' +
      '<div class="stat"><div class="k">写下的字数</div><div class="v">' + totalChars() + "</div></div>" +
    "</div>";
    var errorHtml = "";
    if (v.errors.length) {
      errorHtml = '<div class="form-error"><strong>还差一点点，才能提交</strong><ul>' + v.errors.map(function (e) {
        return "<li>" + esc(e.text) + ' <button type="button" class="link-btn" data-action="goto" data-index="' +
          e.chapter + '">去修改</button></li>';
      }).join("") + "</ul></div>";
    }
    var serverHtml = state.serverError ?
      '<div class="form-error"><strong>提交没有成功</strong><br>' + esc(state.serverError) + "</div>" : "";
    var chapterStats = chapters.map(function (ch, i) {
      return '<button type="button" class="review-chapter" data-action="goto" data-index="' + i + '">' +
        '<span class="rc-no">' + esc(ch.no) + '</span><span class="rc-name">' + esc(ch.title) + "</span>" +
        '<span class="rc-count">' + chapterCounts(ch) + "</span></button>";
    }).join("");
    return renderTabs(-1) +
      '<header class="review-head"><p class="eyebrow">FINAL CHECK</p>' +
      '<h1 class="serif chapter-title">最后检查一下</h1>' +
      '<p class="chapter-sub">点下面每一章可以回去修改。确认没问题后点「提交答卷」，还会再让你确认一次。</p></header>' +
      stats + serverHtml + errorHtml +
      '<div class="review-chapters">' + chapterStats + "</div>";
  }

  function renderConfirm() {
    var v = validation();
    var min = Number(SURVEY.min_answers) || 0;
    var note = "";
    if (PREVIOUS_ATTEMPTS > 0) {
      note = '<p class="attempt-note">这次提交会保存为第 ' + (PREVIOUS_ATTEMPTS + 1) +
        " 次，不会覆盖之前提交的记录。</p>";
    }
    var errorHtml = state.serverError ?
      '<div class="form-error"><strong>上传没有成功</strong><br>' + esc(state.serverError) + "</div>" : "";
    var chapterStats = chapters.map(function (ch, i) {
      return '<button type="button" class="review-chapter" data-action="goto" data-index="' + i + '">' +
        '<span class="rc-no">' + esc(ch.no) + '</span><span class="rc-name">' + esc(ch.title) + "</span>" +
        '<span class="rc-count">' + chapterCounts(ch) + "</span></button>";
    }).join("");
    return (
      renderTabs(-1) +
      '<header class="review-head"><p class="eyebrow">FINAL CONFIRM</p>' +
      '<h1 class="serif chapter-title">再确认一遍</h1>' +
      '<p class="chapter-sub">这是你将要上传给发起人的内容。确认无误后，再点底部「确认上传」。</p></header>' +
      errorHtml +
      '<section class="confirm-card">' +
        '<div class="confirm-row"><span>提交人（选填）</span><b>' + esc(state.submitterName || "（未填）") + "</b></div>" +
        '<div class="confirm-row"><span>问卷版本</span><b>' + esc(SURVEY.label || SURVEY.version) + " · " + all.length + " 题</b></div>" +
        '<div class="confirm-row"><span>已作答</span><b>' + v.answered + " 题（要求至少 " + min + " 题）</b></div>" +
        '<div class="confirm-row"><span>提交编号</span><code class="submit-id">' + esc(state.submitId) + "</code></div>" +
        note +
        '<p class="tips">上传后你这边只会看到「已完成」；答案会保存到发起人的电脑上。' +
        '如果发现哪里要改，点下面的章节或「返回检查」。</p>' +
      "</section>" +
      '<div class="review-chapters">' + chapterStats + "</div>"
    );
  }

  function updateBar() {
    var n = answeredCount();
    if (answeredEl) answeredEl.textContent = "已完成 " + n + " / " + all.length;
    if (barEl) barEl.style.width = (all.length ? (n / all.length) * 100 : 0) + "%";
    if (state.mode === "review") {
      var ok = validation().ok;
      if (prevBtn) { prevBtn.textContent = "← 返回修改"; prevBtn.hidden = false; }
      if (nextBtn) {
        nextBtn.textContent = "提交答卷";
        nextBtn.disabled = !ok;
      }
    } else if (state.mode === "confirm") {
      if (prevBtn) { prevBtn.textContent = "← 返回检查"; prevBtn.hidden = false; }
      if (nextBtn) {
        nextBtn.textContent = state.submitting ? "上传中…" : "确认上传";
        nextBtn.disabled = state.submitting || !validation().ok;
      }
    } else {
      var last = state.index >= chapters.length - 1;
      if (prevBtn) { prevBtn.textContent = "上一章"; prevBtn.hidden = state.index === 0; }
      if (nextBtn) { nextBtn.textContent = last ? "检查答卷 →" : "下一章"; nextBtn.disabled = false; }
    }
  }

  function render() {
    var view = state.mode === "review" ? renderReview() :
      state.mode === "confirm" ? renderConfirm() : renderChapter();
    appEl.innerHTML = renderSubmitterCard() + view;
    updateBar();
  }

  // ------------------------------------------------------------------ events
  appEl.addEventListener("click", function (ev) {
    var btn = ev.target && ev.target.closest ? ev.target.closest("[data-action]") : null;
    if (!btn) return;
    var action = btn.getAttribute("data-action");

    if (action === "clear-draft") {
      if (window.confirm("清空已经填写的本地草稿？此操作不能撤销。")) {
        resetEverything();
        toast("本地草稿已清空");
      }
      return;
    }

    if (action === "goto") {
      state.mode = "chapter";
      state.index = clampIndex(btn.getAttribute("data-index"));
      state.serverError = "";
      render();
      saveDraft();
      scrollTop();
      return;
    }

    if (action === "pick") {
      var qid = btn.getAttribute("data-qid");
      var q = qmap[qid];
      if (!q) return;
      var kind = btn.getAttribute("data-kind");
      var value = btn.getAttribute("data-value");

      if (kind === "single") {
        state.answers[qid] = value;
        var card = btn.closest(".q");
        if (card) {
          var opts = card.querySelectorAll(".opt");
          for (var i = 0; i < opts.length; i++) opts[i].classList.toggle("on", opts[i] === btn);
        }
      } else if (kind === "multi") {
        var arr = Array.isArray(state.answers[qid]) ? state.answers[qid].slice() : [];
        var pos = arr.indexOf(value);
        if (pos >= 0) arr.splice(pos, 1);
        else {
          if (q.max_select && arr.length >= Number(q.max_select)) {
            toast("最多选 " + q.max_select + " 项");
            return;
          }
          arr.push(value);
        }
        state.answers[qid] = arr;
        var selected = arr.indexOf(value) >= 0;
        btn.classList.toggle("on", selected);
        btn.setAttribute("aria-pressed", selected ? "true" : "false");
        var meter = document.getElementById("count-" + qid);
        if (meter) meter.textContent = "已选 " + arr.length + " / " + q.max_select;
      } else if (kind === "scale") {
        state.answers[qid] = Number(value);
        var card2 = btn.closest(".q");
        if (card2) {
          var dots = card2.querySelectorAll(".scale-dot");
          for (var j = 0; j < dots.length; j++) dots[j].classList.toggle("selected", dots[j] === btn);
        }
      }
      state.serverError = "";
      saveDraft();
      updateBar();
    }
  });

  appEl.addEventListener("input", function (ev) {
    var el = ev.target;
    if (!el || !el.getAttribute) return;
    var field = el.getAttribute("data-field");
    if (field === "submitterName") {
      state.submitterName = el.value;
      saveDraft();
      return;
    }
    var qid = el.getAttribute("data-input");
    if (!qid) return;
    state.answers[qid] = el.value;
    state.serverError = "";
    saveDraft();
    updateBar();
  });

  if (prevBtn) prevBtn.addEventListener("click", function () {
    if (state.mode === "confirm") {
      state.mode = "review";
    } else if (state.mode === "review") {
      state.mode = "chapter";
      state.index = chapters.length - 1;
    } else if (state.index > 0) {
      state.index--;
    }
    state.serverError = "";
    render();
    saveDraft();
    scrollTop();
  });

  function submitAnswers() {
    if (state.submitting) return;
    var v = validation();
    if (!v.ok) {
      state.serverError = v.errors[0].text;
      render();
      toast(v.errors[0].text);
      return;
    }
    state.submitting = true;
    state.serverError = "";
    updateBar();

    fetch("/api/submit", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        submitId: state.submitId,
        version: SURVEY.version,
        answers: state.answers,
        submitterName: state.submitterName
      })
    }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (data) {
        return { status: res.status, data: data };
      });
    }).then(function (r) {
      if (r.status === 401) {
        location.href = "/auth/start?next=" + encodeURIComponent(location.pathname);
        return;
      }
      if (r.status === 200 && r.data && r.data.ok) {
        clearDraft();
        location.replace("/done?v=" + encodeURIComponent(SURVEY.version));
        return;
      }
      state.submitting = false;
      var msg = "上传失败，请稍后再试。";
      if (r.data) {
        if (r.data.error === "min_answers") {
          msg = "至少完成 " + r.data.required + " 道题（当前 " + r.data.answered + " 道）。全部是点选，很快的。";
        } else if (r.data.error === "missing_required") {
          msg = "还有必答题没完成：" + (r.data.title || "");
        } else if (r.data.message) {
          msg = r.data.message;
        }
      }
      state.serverError = msg;
      render();
      toast(msg);
      scrollTop();
    }).catch(function () {
      state.submitting = false;
      state.serverError = "网络开小差了，请检查网络后再试（重新点「确认上传」会沿用同一个提交编号，不会重复保存）。";
      render();
      toast("网络开小差了，请再试一次");
    });
  }

  if (nextBtn) nextBtn.addEventListener("click", function () {
    if (state.mode === "chapter") {
      if (state.index >= chapters.length - 1) state.mode = "review";
      else state.index++;
      state.serverError = "";
      render();
      saveDraft();
      scrollTop();
      return;
    }
    if (state.mode === "review") {
      var v = validation();
      if (!v.ok) {
        state.serverError = v.errors[0].text;
        render();
        toast(v.errors[0].text);
        return;
      }
      state.mode = "confirm";
      state.serverError = "";
      render();
      scrollTop();
      return;
    }
    submitAnswers();
  });

  if (!chapters.length) {
    appEl.innerHTML = '<div class="form-error">问卷加载失败，请刷新页面重试。</div>';
    return;
  }

  loadDraft();
  if (!state.submitId) state.submitId = newSubmitId();
  state.index = clampIndex(state.index);
  saveDraft();
  render();
})();
