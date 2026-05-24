from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from utils.prompts import JD_PROMPT

llm = ChatOpenAI(model="gpt-4o", temperature=0)


def analyze_jd(jd: str):
    prompt = PromptTemplate.from_template(JD_PROMPT)

    chain = prompt | llm

    result = chain.invoke({"jd": jd})

    return result.content
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from utils.prompts import RESUME_PROMPT

llm = ChatOpenAI(model="gpt-4o", temperature=0.3)


def optimize_resume(jd: str, resume: str):
    prompt = PromptTemplate.from_template(RESUME_PROMPT)

    chain = prompt | llm

    result = chain.invoke({
        "jd": jd,
        "resume": resume
    })

    return result.content
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from utils.prompts import INTERVIEW_PROMPT

llm = ChatOpenAI(model="gpt-4o")


def generate_questions(jd: str):
    prompt = PromptTemplate.from_template(INTERVIEW_PROMPT)

    chain = prompt | llm

    result = chain.invoke({"jd": jd})

    return result.content
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from utils.prompts import SCORE_PROMPT

llm = ChatOpenAI(model="gpt-4o")


def score_answer(question: str, answer: str):
    prompt = PromptTemplate.from_template(SCORE_PROMPT)

    chain = prompt | llm

    result = chain.invoke({
        "question": question,
        "answer": answer
    })

    return result.content
from langchain_openai import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.docstore.document import Document


embedding = OpenAIEmbeddings(
    model="text-embedding-3-small"
)


def build_vector_store(texts):
    docs = [Document(page_content=t) for t in texts]

    vector_db = FAISS.from_documents(docs, embedding)

    vector_db.save_local("faiss_index")


def search_docs(query):
    db = FAISS.load_local(
        "faiss_index",
        embedding,
        allow_dangerous_deserialization=True
    )

    docs = db.similarity_search(query, k=3)

    return [d.page_content for d in docs]
from fastapi import FastAPI
from pydantic import BaseModel

from agents.jd_agent import analyze_jd
from agents.resume_agent import optimize_resume
from agents.interview_agent import generate_questions
from agents.score_agent import score_answer

app = FastAPI()


class ResumeRequest(BaseModel):
    jd: str
    resume: str


class JDRequest(BaseModel):
    jd: str


class ScoreRequest(BaseModel):
    question: str
    answer: str


@app.get("/")
def root():
    return {"message": "AI Resume Agent Running"}


@app.post("/analyze-jd")
def analyze(data: JDRequest):
    result = analyze_jd(data.jd)
    return {"result": result}


@app.post("/optimize-resume")
def optimize(data: ResumeRequest):
    result = optimize_resume(data.jd, data.resume)
    return {"result": result}


@app.post("/generate-interview")
def interview(data: JDRequest):
    result = generate_questions(data.jd)
    return {"result": result}


@app.post("/score-answer")
def score(data: ScoreRequest):
    result = score_answer(
        data.question,
        data.answer
    )

    return {"result": result}
cd backend

pip install -r requirements.txt

uvicorn main:app --reload
{
  "name": "resume-agent-ui",
  "private": true,
  "scripts": {
    "dev": "next dev"
  },
  "dependencies": {
    "next": "latest",
    "react": "latest",
    "react-dom": "latest"
  }
}
'use client'

import { useState } from 'react'

export default function Home() {
  const [jd, setJd] = useState('')
  const [resume, setResume] = useState('')
  const [result, setResult] = useState('')

  const optimizeResume = async () => {
    const res = await fetch('http://127.0.0.1:8000/optimize-resume', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        jd,
        resume
      })
    })

    const data = await res.json()

    setResult(data.result)
  }

  return (
    <div className="p-10 max-w-5xl mx-auto">
      <h1 className="text-4xl font-bold mb-6">
        AI Resume Agent
      </h1>

      <textarea
        placeholder="Paste Job Description"
        className="border w-full p-4 h-40 mb-4"
        value={jd}
        onChange={(e) => setJd(e.target.value)}
      />

      <textarea
        placeholder="Paste Resume"
        className="border w-full p-4 h-40 mb-4"
        value={resume}
        onChange={(e) => setResume(e.target.value)}
      />

      <button
        onClick={optimizeResume}
        className="bg-black text-white px-6 py-3 rounded-xl"
      >
        Optimize Resume
      </button>

      <div className="mt-10 whitespace-pre-wrap border p-6 rounded-xl">
        {result}
      </div>
    </div>
  )
}
cd frontend

npm install

npm run dev