import { useEffect, useState } from "react";
import { getSurvey, submitSurvey, getRecommendations } from "../api/api";

export default function Survey({ setStep, setRecs, userId }) {
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [qIndex, setQIndex] = useState(0);

  useEffect(() => {
    getSurvey().then(setQuestions).catch(()=>{});
  }, []);

  const toggleOption = (optId) => {
    setAnswers(prev => {
      const current = prev[qIndex] || [];
      return {
        ...prev,
        [qIndex]: current.includes(optId)
          ? current.filter(x => x !== optId)
          : [...current, optId]
      };
    });
  };

  const setScale = (value) => {
    setAnswers(prev => ({ ...prev, [qIndex]: [value] }));
  };

  const submit = async () => {
    const optionIds = Object.values(answers).flat();

    await submitSurvey(userId, optionIds);
    const data = await getRecommendations(userId);

    setRecs(data);
    setStep("results");
  };

  const q = questions[qIndex] || {};

  const progress = questions.length ? Math.round(((qIndex+1)/questions.length)*100) : 0;

  return (
    <div className="survey-container">
      <div className="survey-progress-track">
        <div className="survey-progress-fill" style={{ width: `${progress}%` }} />
      </div>
      <div className="survey-counter">{qIndex+1} / {questions.length}</div>

      <h2 className="survey-question">{q?.question}</h2>
      <div className="survey-options">
        {q.options && q.options.map(opt => {
          const selected = (answers[qIndex] || []).includes(opt.id);
          return (
            <button key={opt.id} className={`option-btn ${selected? 'option-selected':''}`} onClick={() => toggleOption(opt.id)}>
              <div className="opt-check">{selected? '✓' : ''}</div>
              <div>{opt.label}</div>
            </button>
          );
        })}

        {/* scale-only questions: when options empty treat as scale */}
        {q.options && q.options.length === 0 && (
          <div className="scale-buttons-row">
            {[1,2,3,4,5].map(n => (
              <button key={n} className={`scale-btn ${ (answers[qIndex] || [])[0] === n ? 'scale-selected' : '' }`} onClick={() => setScale(n)}>
                {n}
              </button>
            ))}
          </div>
        )}
      </div>

      <div className="nav-buttons">
        <button onClick={() => setQIndex(Math.max(0, qIndex-1))} disabled={qIndex===0}>Back</button>
        {qIndex < questions.length - 1 ? (
          <button onClick={() => setQIndex(qIndex + 1)}>Next</button>
        ) : (
          <button className="submit-btn" onClick={submit}>Submit</button>
        )}
      </div>
    </div>
  );
}