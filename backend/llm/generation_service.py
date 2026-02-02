# backend/llm/generation_service.py

import os
from typing import Dict, Any, List
from openai import OpenAI # Requires openai package
from backend.llm.prompt_templates import SYSTEM_PROMPT, USER_PROMPT # type: ignore

class LLMGenerationService:
    def __init__(self, model_name: str = "gpt-4-turbo-preview"):
        self.model_name = model_name
        self.client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY")) # Initialize OpenAI client
        if not self.client.api_key:
            print("[LLMGenerationService] Warning: OPENAI_API_KEY environment variable not set. LLM calls might fail.")
        print(f"[LLMGenerationService] Initialized with model: {model_name}")

    async def generate_response(self, query: str, context: str) -> Dict[str, Any]:
        """Generates a response using the LLM based on the query and provided context."""
        print(f"[LLMGenerationService] Generating response for query: '{query}' with context length: {len(context)}")

        if not self.client.api_key:
            print("[LLMGenerationService] OpenAI client not initialized (API key missing), returning mock response.")
            mock_generated_text = f"Based on the provided context, the answer to \"{query}\" is a mocked LLM response due to missing API key. The context states: \"{context[:100]}...\" (Source: Doc_123, Page 1)"
            return {"generated_text": mock_generated_text, "model_used": self.model_name}

        # Apply prompt templates
        formatted_system_prompt = SYSTEM_PROMPT.format(context=context)
        formatted_user_prompt = USER_PROMPT.format(query=query)

        messages = [
            {"role": "system", "content": formatted_system_prompt},
            {"role": "user", "content": formatted_user_prompt},
        ]
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )
            generated_text = response.choices[0].message.content
        except Exception as e:
            print(f"Error calling LLM: {e}")
            generated_text = "I am currently unable to generate a response." # Fallback

        return {"generated_text": generated_text, "model_used": self.model_name}

# Example Usage
if __name__ == "__main__":
    import asyncio

    async def main():
        llm_service = LLMGenerationService()
        query = "What are the main causes of climate change?"
        context = "Climate change is primarily caused by human activities, especially the burning of fossil fuels, deforestation, and industrial processes. These activities release greenhouse gases like carbon dioxide and methane into the atmosphere. (Source: IPCC Report, Page 10)"
        
        response = await llm_service.generate_response(query, context)
        print("\n--- LLM Generated Response ---")
        print(response["generated_text"])

    asyncio.run(main())
