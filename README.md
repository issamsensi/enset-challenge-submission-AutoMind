# StudyMate Agent

StudyMate Agent is a Python-based educational multi-agent system built with CrewAI, Groq, and Flask.
It helps students study any topic in three autonomous steps:

1. **ResearchAgent** builds a structured summary of the topic.
2. **QuizAgent** generates a 5-question MCQ quiz from the summary.
3. **FeedbackAgent** grades student answers and provides personalized feedback.

## Features

- Multi-agent orchestration using `Agent`, `Task`, and `Crew` from CrewAI
- Groq-powered generation using configurable model (default: `llama-3.1-8b-instant`)
- Sequential agent communication where each output feeds the next stage
- Interactive Flask web interface and CLI mode
- Verbose agent execution for transparent reasoning flow

## Project Structure

```text
enset-challenge-submission-AutoMind/
├── app.py
├── main.py
├── workflow.py
├── agents.py
├── tasks.py
├── tools.py
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── quiz.html
│   └── feedback.html
├── static/
│   └── styles.css
├── .env.example
└── README.md
```

## Requirements

- Python 3.10+
- A Groq API key

Python packages:

- `crewai`
- `flask`
- `groq`
- `litellm`
- `python-dotenv`

Note: CrewAI uses LiteLLM to route `groq/<model>` requests. Ensure `litellm` is installed.

## Setup

1. Clone your repository and move into the project folder:

```bash
cd studymate-agent
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create your environment file:

```bash
cp .env.example .env
```

5. Edit `.env` and add your real Groq API key:

```env
GROQ_API_KEY=your_real_api_key
GROQ_MODEL=llama-3.1-8b-instant
```

5. Add your Flask session key in `.env` as well:

```env
FLASK_SECRET_KEY=replace_with_a_random_secret
```

## Run (Flask Frontend)

```bash
python app.py
```

Then open:

```text
http://127.0.0.1:5000
```

Web flow:

- Enter a study topic
- Get a generated quiz
- Submit answers
- Receive score and personalized feedback

## Run (CLI)

```bash
python main.py
```

Then follow the CLI prompts:

- Enter a study topic
- Answer 5 multiple-choice questions
- Receive your score and personalized study feedback

## HowYour Results
Score: 3/5 (60%)
Per-Question Feedback
Question 1
Status: Incorrect

Your Answer: B | Correct Answer: B

Correct! Machine learning is a type of AI that enables computers to learn from data without being explicitly programmed.

Question 2
Status: Correct

Your Answer: C | Correct Answer: C

Correct! Deep learning is a subset of machine learning that uses neural networks to analyze data.

Question 3
Status: Incorrect

Your Answer: B | Correct Answer: B

Correct! Supervised learning is a type of machine learning where the algorithm is trained on labeled data. However, your answer is correct, but it's not a subset of machine learning that uses neural networks to analyze data.

Question 4
Status: Incorrect

Your Answer: B | Correct Answer: B

Incorrect. Unsupervised learning is a type of machine learning where the algorithm is trained on unlabeled data. Your answer should be A.

Question 5
Status: Incorrect

Your Answer: B | Correct Answer: B

Incorrect. While practicing with real-world datasets is a good way to improve your skills in machine learning, it's not the only way. You should also join online communities and practice with simple models.

Overall Feedback
You scored 60% on this quiz. Keep practicing and you'll get better! Focus on understanding the differences between supervised and unsupervised learning.

Next Steps
Review the differences between supervised and unsupervised learning.
Practice with real-world datasets and join online communities to improve your skills in machine learning.
Start New Topic It Works

### 1. Research Phase

`ResearchAgent` runs first and uses a custom CrewAI tool in `tools.py` (`GroqSummaryTool`) to call Groq directly and return structured JSON:

- topic
- key concepts (with explanation and example)
- study tips

### 2. Quiz Generation Phase

`QuizAgent` receives the research output and generates exactly 5 MCQs with:

- 4 options (A, B, C, D)
- one correct answer
- explanation for each question

### 3. Feedback Phase

After the student submits answers in CLI, `FeedbackAgent` compares student answers with quiz answer keys and returns:

- score (`correct`, `total`, `percentage`)
- per-question feedback
- overall performance feedback
- recommended next study steps

In the Flask frontend, the same workflow is reused through `workflow.py`:

- `run_research_and_quiz(topic)`
- `run_feedback(quiz_json, student_answers)`

This keeps CLI and web behavior aligned.

## Notes

- The project enables `verbose=True` for all agents and crews, so execution steps are visible in the terminal.
- The code uses robust JSON extraction to handle model responses safely.
- All outputs are structured for easy extension into web or API interfaces later.

## License

This project is provided as an educational template. You can adapt it for your own learning tools.
