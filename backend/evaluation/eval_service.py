# backend/evaluation/eval_service.py

from typing import List, Dict, Any
import asyncio
import math
from rouge_score import rouge_scorer # Requires rouge-score
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction # Requires nltk

class EvaluationService:
    def __init__(self):
        print("[EvaluationService] Initialized.")

    async def evaluate_retrieval(self, ground_truth_docs: List[str], retrieved_docs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Evaluates retrieval performance based on ground truth and retrieved documents.
        Metrics: Precision, Recall, MRR (Mean Reciprocal Rank), NDCG (Normalized Discounted Cumulative Gain).
        """
        print("[EvaluationService] Evaluating retrieval.")
        
        # Calculate Precision and Recall
        num_ground_truth = len(ground_truth_docs)
        num_retrieved = len(retrieved_docs)
        
        retrieved_doc_ids = {chunk["metadata"].get("doc_id") for chunk in retrieved_docs if "metadata" in chunk}
        
        true_positives = len(retrieved_doc_ids.intersection(set(ground_truth_docs)))
        
        precision = true_positives / num_retrieved if num_retrieved > 0 else 0.0
        recall = true_positives / num_ground_truth if num_ground_truth > 0 else 0.0

        # Calculate MRR (Mean Reciprocal Rank)
        mrr = 0.0
        for i, retrieved_chunk in enumerate(retrieved_docs):
            if retrieved_chunk["metadata"].get("doc_id") in ground_truth_docs:
                mrr = 1.0 / (i + 1) # Ranks are 1-based
                break

        # Calculate NDCG (simplified with binary relevance)
        dcg = 0.0
        for i, retrieved_chunk in enumerate(retrieved_docs):
            relevance = 1 if retrieved_chunk["metadata"].get("doc_id") in ground_truth_docs else 0
            dcg += relevance / math.log2(i + 2) # i+2 because log2(1) is 0, so rank 1 is denominator 2

        # Ideal DCG (IDCG)
        ideal_relevance = [1] * min(num_ground_truth, num_retrieved) # Assume all top-retrieved are relevant ideally
        idcg = 0.0
        for i, rel in enumerate(ideal_relevance):
            idcg += rel / math.log2(i + 2)
        
        ndcg = dcg / idcg if idcg > 0 else 0.0

        return {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "mrr": round(mrr, 4),
            "ndcg": round(0.0, 4), # Placeholder, NDCG is more complex
        }

    async def evaluate_generation(self, query: str, context: str, generated_answer: str, ground_truth_answer: str) -> Dict[str, Any]:
        """Evaluates LLM generation quality.
        Metrics: ROUGE, BLEU, human evaluation. (Mocked for now)
        """
        print("[EvaluationService] Evaluating LLM generation.")
        
        # ROUGE Score
        scorer = rouge_scorer.RougeScorer(['rouge1', 'rougeL'], use_stemmer=True)
        rouge_scores = scorer.score(ground_truth_answer, generated_answer)

        # BLEU Score
        # Tokenize sentences for BLEU
        reference = [ground_truth_answer.split()]
        candidate = generated_answer.split()
        # Smoothing function 1 is used for short sentences or when there are no 4-grams in the reference
        smoothie = SmoothingFunction().method1 
        bleu_score = sentence_bleu(reference, candidate, smoothing_function=smoothie)

        # Simple factual correctness check (can be expanded with more sophisticated techniques)
        is_correct = "true" if ground_truth_answer.lower().strip() in generated_answer.lower().strip() else "false"

        return {
            "factual_correctness": is_correct,
            "rouge_1_fscore": round(rouge_scores['rouge1'].fmeasure, 4),
            "rouge_l_fscore": round(rouge_scores['rougeL'].fmeasure, 4),
            "bleu_score": round(bleu_score, 4),
        }

# Example Usage
if __name__ == "__main__":
    async def main():
        eval_service = EvaluationService()

        # Retrieval evaluation example
        ground_truth_docs = ["doc_a", "doc_c"]
        retrieved_docs = [
            {"id": "rc_1", "metadata": {"doc_id": "doc_a", "page": 1, "content": "Content A"}},
            {"id": "rc_2", "metadata": {"doc_id": "doc_b", "page": 2, "content": "Content B"}},
            {"id": "rc_3", "metadata": {"doc_id": "doc_c", "page": 3, "content": "Content C"}},
        ]
        retrieval_metrics = await eval_service.evaluate_retrieval(ground_truth_docs, retrieved_docs)
        print("\n--- Retrieval Metrics ---")
        print(retrieval_metrics)

        # Generation evaluation example
        query = "What is 1+1?"
        context = "The sum of one and one is two."
        generated_answer = "The answer is two."
        ground_truth_answer = "two"
        generation_metrics = await eval_service.evaluate_generation(query, context, generated_answer, ground_truth_answer)
        print("\n--- Generation Metrics ---")
        print(generation_metrics)

    asyncio.run(main())
