(() => {
  const app = document.getElementById("quiz-app");
  if (!app) return;

  const intro = document.getElementById("quiz-intro");
  const session = document.getElementById("quiz-session");
  const result = document.getElementById("quiz-result");
  const errorElement = document.getElementById("quiz-error");
  const csrfToken = app.querySelector("[name=csrfmiddlewaretoken]").value;
  const answers = {};
  let questions = [];
  let currentIndex = 0;
  let attemptId = null;
  let timer = null;
  let submitting = false;
  let deadline = 0;

  async function request(url, options = {}) {
    const response = await fetch(url, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken,
        ...(options.headers || {}),
      },
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "Haýyş ýerine ýetirilmedi.");
    return payload;
  }

  function showError(message) {
    errorElement.textContent = message;
    errorElement.hidden = false;
  }

  function formatTime(seconds) {
    const minutes = Math.floor(seconds / 60);
    const remainder = seconds % 60;
    return `${String(minutes).padStart(2, "0")}:${String(remainder).padStart(2, "0")}`;
  }

  async function loadInfo() {
    try {
      const info = await request(app.dataset.infoUrl);
      document.getElementById("quiz-question-count").textContent = String(info.question_count);
      document.getElementById("quiz-duration").textContent = `${Math.ceil(info.duration_seconds / 60)} minut`;
      document.getElementById("quiz-pass-score").textContent = `${info.passing_score}%`;
      const startButton = document.getElementById("start-quiz");
      startButton.disabled = !info.can_start;
      if (!info.can_start) {
        showError("Bu test eýýäm tabşyryldy. Täzeden tabşyrmak üçin administrator rugsat bermeli.");
      }
    } catch (error) {
      showError(error.message);
    }
  }

  async function startQuiz() {
    errorElement.hidden = true;
    const button = document.getElementById("start-quiz");
    button.disabled = true;
    try {
      const started = await request(app.dataset.startUrl, {
        method: "POST",
        body: JSON.stringify({ section: app.dataset.section }),
      });
      attemptId = started.attempt_id;
      questions = started.questions;
      deadline = new Date(started.started_at).getTime() + started.duration_seconds * 1000;
      intro.hidden = true;
      session.hidden = false;
      document.getElementById("quiz-name").textContent = document.title.split(" — ")[0];
      renderQuestion();
      timer = window.setInterval(updateTimer, 250);
      updateTimer();
    } catch (error) {
      button.disabled = false;
      showError(error.message);
    }
  }

  function updateTimer() {
    const remaining = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
    const timerElement = document.getElementById("remaining-time");
    timerElement.textContent = formatTime(remaining);
    timerElement.classList.toggle("is-low", remaining <= 60);
    if (remaining === 0) submitQuiz(true);
  }

  function renderQuestion() {
    const question = questions[currentIndex];
    document.getElementById("question-title").textContent = `Sorag ${currentIndex + 1}`;
    document.getElementById("question-position").textContent = `${currentIndex + 1} / ${questions.length}`;
    document.getElementById("question-text").textContent = question.text;
    document.getElementById("answered-count").textContent =
      `${Object.keys(answers).length} / ${questions.length} jogap berildi`;
    document.getElementById("quiz-progress-fill").style.width =
      `${((currentIndex + 1) / questions.length) * 100}%`;
    document.getElementById("answer-status").textContent = answers[question.id]
      ? "Jogabyňyz ýazga alyndy. Netije test tamamlanandan soň görkeziler."
      : "";

    const options = document.getElementById("answer-options");
    options.replaceChildren();
    question.options.forEach((option, optionIndex) => {
      const label = document.createElement("label");
      label.className = "answer-option";
      const radio = document.createElement("input");
      radio.type = "radio";
      radio.name = "quiz-answer";
      radio.value = option.id;
      radio.checked = answers[question.id] === option.id;
      radio.addEventListener("change", () => {
        answers[question.id] = option.id;
        renderQuestion();
        const selected = document.querySelector("#answer-options input:checked");
        if (selected) selected.focus();
      });
      const marker = document.createElement("span");
      marker.className = "option-marker";
      marker.textContent = String.fromCharCode(65 + optionIndex);
      const text = document.createElement("span");
      text.textContent = option.text;
      label.append(radio, marker, text);
      options.append(label);
    });

    const navigation = document.getElementById("question-navigation");
    navigation.replaceChildren();
    questions.forEach((item, index) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "question-jump";
      if (index === currentIndex) button.classList.add("is-current");
      if (answers[item.id]) button.classList.add("is-answered");
      button.textContent = String(index + 1);
      button.setAttribute("aria-label", `Sorag ${index + 1}${answers[item.id] ? ", jogap berildi" : ", jogapsyz"}`);
      button.addEventListener("click", () => {
        currentIndex = index;
        renderQuestion();
      });
      navigation.append(button);
    });
    document.getElementById("previous-question").disabled = currentIndex === 0;
    document.getElementById("next-question").disabled = currentIndex === questions.length - 1;
    const unanswered = questions.length - Object.keys(answers).length;
    document.getElementById("unanswered-notice").textContent =
      unanswered ? `${unanswered} soraga jogap berilmedi` : "Ähli soraglara jogap berildi";
  }

  function appendResultQuestion(question, index) {
    const card = document.createElement("article");
    card.className = "review-card";
    const heading = document.createElement("h2");
    heading.textContent = `${index + 1}. ${question.text}`;
    const list = document.createElement("ul");
    list.className = "review-options";
    question.options.forEach((option) => {
      const item = document.createElement("li");
      item.textContent = option.text;
      if (option.id === question.correct_answer) {
        item.classList.add("is-correct");
        item.append(document.createTextNode(" — Dogry jogap"));
      } else if (option.id === question.selected_answer) {
        item.classList.add("is-wrong");
      }
      list.append(item);
    });
    const feedback = document.createElement("p");
    if (!question.selected_answer) {
      feedback.className = "answer-feedback is-wrong";
      feedback.textContent = `Soraga jogap berilmedi. Dogry jogap: ${question.options.find((item) => item.id === question.correct_answer).text}`;
    } else if (question.is_correct) {
      feedback.className = "answer-feedback is-correct";
      feedback.textContent = "Jogabyňyz dogry!";
    } else {
      feedback.className = "answer-feedback is-wrong";
      feedback.textContent = `Jogabyňyz nädogry. Dogry jogap: ${question.options.find((item) => item.id === question.correct_answer).text}`;
    }
    const explanation = document.createElement("p");
    explanation.textContent = question.explanation;
    card.append(heading, list, feedback, explanation);
    document.getElementById("review-answers").append(card);
  }

  function showResult(data) {
    window.clearInterval(timer);
    session.hidden = true;
    result.hidden = false;
    document.getElementById("result-heading").textContent = data.passed
      ? "Üstünlikli geçdiňiz!"
      : "Synagdan geçip bilmediňiz";
    document.getElementById("result-correct").textContent = String(data.correct_count);
    document.getElementById("result-incorrect").textContent = String(data.incorrect_count);
    document.getElementById("result-unanswered").textContent = String(data.unanswered_count);
    document.getElementById("result-total").textContent = String(data.total_questions);
    document.getElementById("result-grade").textContent = String(data.grade);
    document.getElementById("result-score").textContent = `${data.score}%`;
    document.getElementById("result-status").textContent = data.passed
      ? "Netije: üstünlikli geçdi"
      : "Netije: geçmedi";
    data.questions.forEach(appendResultQuestion);
  }

  async function submitQuiz(expired = false) {
    if (submitting || !attemptId) return;
    if (!expired) {
      const unanswered = questions.length - Object.keys(answers).length;
      const prompt = unanswered
        ? `${unanswered} sorag jogapsyz. Testi tabşyrmagy tassyklaýarsyňyzmy?`
        : "Testi tabşyrmagy tassyklaýarsyňyzmy?";
      if (!window.confirm(prompt)) return;
    }
    submitting = true;
    window.clearInterval(timer);
    document.getElementById("submit-quiz").disabled = true;
    try {
      const submitUrl = app.dataset.submitUrlTemplate.replace("/0/", `/${attemptId}/`);
      const data = await request(submitUrl, {
        method: "POST",
        body: JSON.stringify({ answers }),
      });
      showResult(data);
    } catch (error) {
      submitting = false;
      showError(error.message);
      document.getElementById("submit-quiz").disabled = false;
    }
  }

  document.getElementById("start-quiz").addEventListener("click", startQuiz);
  document.getElementById("previous-question").addEventListener("click", () => {
    currentIndex -= 1;
    renderQuestion();
  });
  document.getElementById("next-question").addEventListener("click", () => {
    currentIndex += 1;
    renderQuestion();
  });
  document.getElementById("submit-quiz").addEventListener("click", () => submitQuiz());
  loadInfo();
})();
