// Bridge between the original compendium (same-origin iframe) and the review app.
// No changes to inline handlers, reset buttons, scoring, or the original page.
(function () {
  'use strict';

  function readCard(card) {
    const { qid: id, quizScope: scope } = card.dataset;
    const buttons = Array.from(card.querySelectorAll('.quiz-opt'));
    const options = buttons.map(b => b.querySelector('.opt-text').textContent.trim());
    const answers = buttons.map(b =>
      /answerQuiz\(\s*this\s*,\s*['"]([A-D])['"]\s*\)/.exec(b.getAttribute('onclick'))?.[1]);
    if (!id || !answers[0] || answers.some(a => a !== answers[0]) ||
        buttons.map(b => b.dataset.opt).join('') !== 'ABCD' || options.some(o => !o)) {
      throw new Error('Invalid quiz card: ' + id);
    }
    const stemNode = card.querySelector('.quiz-q').cloneNode(true);
    stemNode.querySelector('.quiz-num')?.remove();
    const stem = stemNode.textContent.trim();
    const explanation = card.querySelector('.quiz-exp').textContent.replace(/^\s*解析[:：]/, '').trim();
    const [, group, num] = id.split('-');
    const isAdvanced = scope === 'tem4-50';
    return {
      id, scope, stem, options, answer: answers[0], explanation,
      category: isAdvanced ? '专四词汇辨析' : '熟词僻义自测',
      source: isAdvanced ? 'Part 8 · ' + group : 'Part ' + group.slice(1) + ' · 第 ' + num + ' 题'
    };
  }

  function extract(doc = document) {
    const cards = Array.from(doc.querySelectorAll('.quiz-card[data-qid]'), readCard);
    if (new Set(cards.map(q => q.id)).size !== cards.length) {
      throw new Error('Duplicate quiz card IDs');
    }
    return cards;
  }

  // Only report a click when the legacy page accepted the attempt between
  // capture and bubbling. Disabled/repeated clicks never count.
  function onAnswer(callback, doc = document) {
    const attempts = new WeakMap();
    function capture(event) {
      const button = event.target.closest?.('.quiz-opt[data-opt]');
      const card = button?.closest('.quiz-card[data-qid]');
      if (card && !button.disabled && card.dataset.answered !== 'true') {
        attempts.set(event, { card, button });
      }
    }
    function report(event) {
      const pending = attempts.get(event);
      if (!pending) return;
      attempts.delete(event);
      const { card, button } = pending;
      if (card.dataset.answered !== 'true' || !button.disabled) return;
      const question = readCard(card);
      const chosen = button.dataset.opt;
      callback(question, chosen, question.answer === chosen);
    }
    doc.addEventListener('click', capture, true);
    doc.addEventListener('click', report);
    return () => {
      doc.removeEventListener('click', capture, true);
      doc.removeEventListener('click', report);
    };
  }

  // Inject as text nodes into the generated, same-origin vocabulary page.
  // Content stays inside its existing hidden feedback until a question is graded.
  function addExplanations(notes, doc) {
    for (const card of doc.querySelectorAll('.quiz-card[data-qid]')) {
      const data = notes[card.dataset.qid];
      const feedback = card.querySelector('.quiz-feedback');
      if (!data || !feedback || feedback.querySelector('.lexical-explanation')) continue;
      const q = readCard(card);
      const section = doc.createElement('section');
      section.className = 'lexical-explanation';
      const translation = doc.createElement('p');
      const lead = doc.createElement('strong');
      lead.textContent = '整句翻译：';
      translation.append(lead, data.translation);
      const details = doc.createElement('details');
      details.open = true;
      const summary = doc.createElement('summary');
      summary.textContent = '逐项详解';
      const list = doc.createElement('ol');
      data.explanations.forEach((note, i) => {
        const row = doc.createElement('li');
        const choice = doc.createElement('strong');
        choice.textContent = `${'ABCD'[i]}. ${q.options[i]}${'ABCD'[i] === q.answer ? '（正解）' : ''}`;
        const reason = doc.createElement('p');
        reason.textContent = note;
        row.append(choice, reason);
        list.append(row);
      });
      details.append(summary, list);
      section.append(translation, details);
      feedback.append(section);
    }
  }
  window.LegacyQuiz = { extract, onAnswer, addExplanations };
})();
