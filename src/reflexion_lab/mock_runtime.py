import os
import time
import requests
import json
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

from .schemas import QAExample, JudgeResult, ReflectionEntry
from .prompts import ACTOR_SYSTEM, EVALUATOR_SYSTEM, REFLECTOR_SYSTEM

FIREWORKS_API_KEY = os.getenv("FIREWORKS_API_KEY")

def generate_content_with_retry(system_instruction: str, prompt: str, schema_class=None):
    url = "https://api.fireworks.ai/inference/v1/chat/completions"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Authorization": f"Bearer {FIREWORKS_API_KEY}"
    }
    payload = {
        "model": "accounts/fireworks/models/deepseek-v4-pro",
        "max_tokens": 1000,
        "temperature": 0.0,
        "messages": [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": prompt}
        ]
    }
    if schema_class:
        payload["response_format"] = {"type": "json_object"}
        payload["messages"][0]["content"] += f"\n\nYou must output a valid JSON object strictly matching this schema: {json.dumps(schema_class.model_json_schema())}"

    for attempt in range(10):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            if response.status_code == 200:
                data = response.json()
                text = data["choices"][0]["message"]["content"]
                tokens = data.get("usage", {}).get("total_tokens", 0)
                return text, tokens
            elif response.status_code == 429:
                print(f"\n[Rate Limit] Fireworks API Quota exceeded. Waiting 10s (Attempt {attempt+1}/10)...")
                time.sleep(10)
            else:
                print(f"API Error {response.status_code}: {response.text}")
                time.sleep(5)
        except Exception as e:
            print(f"Request failed: {e}. Retrying...")
            time.sleep(5)
            
    raise Exception("Max retries reached for Fireworks API.")

def actor_answer(example: QAExample, attempt_id: int, agent_type: str, reflection_memory: list[str]) -> tuple[str, int, int]:
    start = time.time()
    context_str = "\n".join([f"[{c.title}] {c.text}" for c in example.context])
    prompt = f"Context:\n{context_str}\n\nQuestion: {example.question}"
    if reflection_memory:
        reflections_str = "\n".join(reflection_memory)
        prompt += f"\n\nReflection Memory:\n{reflections_str}"
        
    text, tokens = generate_content_with_retry(ACTOR_SYSTEM, prompt)
    latency = int((time.time() - start) * 1000)
    return text.strip(), tokens, latency

def evaluator(example: QAExample, answer: str) -> tuple[JudgeResult, int, int]:
    start = time.time()
    prompt = f"Question: {example.question}\nGold Answer: {example.gold_answer}\nPredicted Answer: {answer}"
    
    text, tokens = generate_content_with_retry(EVALUATOR_SYSTEM, prompt, JudgeResult)
    latency = int((time.time() - start) * 1000)
    
    try:
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        judge = JudgeResult.model_validate_json(text.strip())
    except Exception:
        judge = JudgeResult(score=0, reason=f"Failed to parse evaluator response: {text}")
        
    return judge, tokens, latency

def reflector(example: QAExample, attempt_id: int, judge: JudgeResult) -> tuple[ReflectionEntry, int, int]:
    start = time.time()
    context_str = "\n".join([f"[{c.title}] {c.text}" for c in example.context])
    prompt = f"Context:\n{context_str}\n\nQuestion: {example.question}\nEvaluator Reason: {judge.reason}"
    
    text, tokens = generate_content_with_retry(REFLECTOR_SYSTEM, prompt, ReflectionEntry)
    latency = int((time.time() - start) * 1000)
    
    try:
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        reflection = ReflectionEntry.model_validate_json(text.strip())
        reflection.attempt_id = attempt_id
    except Exception:
        reflection = ReflectionEntry(
            attempt_id=attempt_id,
            failure_reason=judge.reason,
            lesson=f"Failed to parse reflection: {text}",
            next_strategy="Try a different approach."
        )
        
    return reflection, tokens, latency
