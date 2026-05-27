const questionText = document.querySelector("#questionText");
const statusText = document.querySelector("#statusText");
const startButton = document.querySelector("#startButton");
const answerButtons = document.querySelectorAll(".answer-button");
const guessArea = document.querySelector("#guessArea");
const guessText = document.querySelector("#guessText");
let gameStarted = false;
let gameEnded = false;

const setLoading = (isLoading) => {
  startButton.disabled = isLoading;
  answerButtons.forEach((button) => {
    button.disabled = isLoading || !button.dataset.ready;
  });
};

const setAnswersEnabled = (enabled) => {
  answerButtons.forEach((button) => {
    button.dataset.ready = enabled ? "true" : "";
    button.disabled = !enabled;
  });
};

const showError = (message = "Controlla che Flask sia avviato.") => {
  statusText.textContent = "Errore di connessione";
  questionText.textContent = `Non riesco a parlare con il backend. ${message}`;
  setAnswersEnabled(false);
  startButton.disabled = false;
};

const getErrorMessage = async (response) => {
  try {
    const data = await response.json();
    return data.error || "Richiesta fallita.";
  } catch (error) {
    return "Richiesta fallita.";
  }
};

const loadQuestion = async () => {
  setLoading(true);
  statusText.textContent = "Sto pensando...";
  guessArea.hidden = true;

  try {
    const response = await fetch("/next-question");

    if (!response.ok) {
      throw new Error(await getErrorMessage(response));
    }

    const data = await response.json();

    if (data.ha_indovinato) {
      const finalGuess = data.ipotesi || "il tuo personaggio";
      questionText.textContent = `Ho indovinato: ${finalGuess}`;
      statusText.textContent = "Personaggio trovato";
      guessText.textContent = finalGuess;
      guessArea.hidden = false;
      gameEnded = true;
      gameStarted = false;
      setAnswersEnabled(false);
      startButton.disabled = false;
      startButton.textContent = "Nuova partita";
      return;
    }

    questionText.textContent = data.prossima_domanda || "Non ho ancora una domanda.";
    statusText.textContent = "Rispondi alla domanda";

    if (data.ipotesi) {
      guessText.textContent = data.ipotesi;
      guessArea.hidden = false;
    }

    setAnswersEnabled(true);
    startButton.disabled = false;
    startButton.textContent = "Nuova domanda";
  } catch (error) {
    showError(error.message);
  }
};

const resetGame = async () => {
  const response = await fetch("/reset", {
    method: "POST",
  });

  if (!response.ok) {
    throw new Error(await getErrorMessage(response));
  }
};

const startGame = async () => {
  if (!gameStarted || gameEnded) {
    setLoading(true);
    statusText.textContent = "Preparo una nuova partita...";
    guessArea.hidden = true;

    try {
      await resetGame();
      gameStarted = true;
      gameEnded = false;
    } catch (error) {
      showError(error.message);
      return;
    }
  }

  await loadQuestion();
};

const sendAnswer = async (risposta) => {
  setLoading(true);
  statusText.textContent = "Risposta inviata...";

  try {
    const response = await fetch("/answer", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ risposta }),
    });

    if (!response.ok) {
      throw new Error(await getErrorMessage(response));
    }

    await loadQuestion();
  } catch (error) {
    showError(error.message);
  }
};

const loadGuess = async () => {
  try {
    const response = await fetch("/guess");

    if (!response.ok) {
      return;
    }

    const data = await response.json();

    if (data.ipotesi) {
      guessText.textContent = data.ipotesi;
      guessArea.hidden = false;
    }
  } catch (error) {
    guessArea.hidden = true;
  }
};

startButton.addEventListener("click", startGame);

answerButtons.forEach((button) => {
  button.addEventListener("click", () => {
    sendAnswer(button.dataset.answer);
  });
});

loadGuess();
