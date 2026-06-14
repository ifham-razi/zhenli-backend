import asyncio
import random
from typing import Any, Dict, List, Optional, Union

from openai import AsyncOpenAI, OpenAI


class LLM:
    def __init__(
        self,
        base_url: str,
        api_key: str,
        model_name: str,
        generation_params: Optional[dict] = None
    ):
        self.client = OpenAI(
            base_url=base_url,
            api_key=api_key
        )
        self.model_name = model_name
        self.generation_params = generation_params or {}

    def generate_embeddings(
        self, input_texts: List[str],
    ):
        response = self.client.embeddings.create(
            model=self.model_name,
            input=input_texts
        )
        return [embedding_data.embedding for embedding_data in response.data]


    def generate(
        self,
        messages: List[Dict[str, str]],
        **params
    ) -> Union[str, Any]:
        """Generate completion from messages."""
        if self.client is not None and hasattr(self.client, 'chat') and hasattr(self.client.chat, 'completions'):
            try:
                merged_params = {**self.generation_params, **params}
                response = self.client.chat.completions.create(  # pyrefly: ignore
                    model=self.model_name,
                    messages=messages,
                    **merged_params,
                )

                if hasattr(response, 'choices'):
                    return response.choices[0].message.content
                else:
                    return response

            except Exception as e:
                if "Error code: 400" in str(e):
                    # Context too long
                    print(f"Generation exceeded context window with {len(messages)} messages. Removing the first assistant message.")
                    first_assistant_message_idx = None
                    for i, message in enumerate(messages):
                        if message["role"] == "assistant":
                            first_assistant_message_idx = i
                            break
                    if first_assistant_message_idx is not None:
                        messages.pop(first_assistant_message_idx)
                        return self.generate(messages, **params)
                raise Exception(f"API call failed: {str(e)}")

        else:
            raise NotImplementedError


class AsyncLLM:
    def __init__(
        self,
        base_url: str,
        api_key: str,
        model_name: str,
        generation_params: Optional[dict] = None
    ):
        self.client = AsyncOpenAI(
            base_url=base_url,
            api_key=api_key
        )
        self.generation_params = generation_params or {}
        self.model_name = model_name

    async def generate_embeddings(
        self, input_texts: List[str],
    ):
        response = await self.client.embeddings.create(
            model=self.model_name,
            input=input_texts
        )
        return [embedding_data.embedding for embedding_data in response.data]

    async def generate(
        self,
        messages: List[Dict[str, str]],
        max_retries_per_model: int = 5,
        include_stop_string=True,
        **params
    ) -> Union[str, Any]:
        if not (self.client and hasattr(self.client, 'chat') and hasattr(self.client.chat, 'completions')):
            raise NotImplementedError("Invalid async client provided.")

        last_exception = None


        for attempt in range(max_retries_per_model):
            try:
                from src.utils.constants import DEFAULT_MAX_TOKENS, HARD_MAX_TOKENS
                merged_params = {**self.generation_params, **params}
                # Cap max_tokens to prevent 402 errors on low credit balances
                if 'max_tokens' not in merged_params:
                    merged_params['max_tokens'] = DEFAULT_MAX_TOKENS
                elif merged_params['max_tokens'] > HARD_MAX_TOKENS:
                    merged_params['max_tokens'] = HARD_MAX_TOKENS

                # Sanitize messages and params for Google API compatibility
                for m in messages:
                    if "content" in m and (m["content"] == [] or m["content"] is None):
                        m["content"] = ""
                
                if 'stop' in merged_params and merged_params['stop'] == []:
                    del merged_params['stop']

                response = await self.client.chat.completions.create(  # pyrefly: ignore
                    model=self.model_name,
                    messages=messages,
                    **merged_params,
                )
                if hasattr(response, 'choices') and response.choices:
                    output =  response.choices[0].message.content
                else:
                    output =  response
                try:
                    stop_reason = response.choices[0].provider_specific_fields['stop_reason']  # type: ignore[attr-defined]
                except Exception:
                    stop_reason = None
                if include_stop_string and stop_reason is not None:
                    output += stop_reason

                return output

            except Exception as e:
                last_exception = e
                error_str = str(e)
                print("Error in AsyncLLM.generate: ", e)

                if "Error code: 402" in error_str and "fewer max_tokens" in error_str:
                    import re
                    match = re.search(r"can only afford (\d+)", error_str)
                    if match:
                        afforded = int(match.group(1))
                        # Reduce by a small buffer (e.g., 50 tokens) to be safe
                        new_max = max(1, afforded - 50)
                        params['max_tokens'] = new_max
                        print(f"Credit limit reached (402). Reducing max_tokens to {new_max} for next attempt.")
                        continue

                if "Error code: 402" in error_str and "Insufficient credits" in error_str:
                    print("Insufficient credits detected. Automatically switching to a free model fallback.")
                    if ":free" not in self.model_name:
                        self.model_name = "google/gemini-2.0-pro-exp-02-05:free"
                        print(f"Fallback model set to {self.model_name}")
                        continue
                    else:
                        print("Already using a free model and still out of credits? Breaking.")
                        break
                        
                if ("Error code: 404" in error_str or "Error code: 429" in error_str) and ":free" in self.model_name:
                    free_models = [
                        "meta-llama/llama-3.3-70b-instruct:free",
                        "google/gemini-2.0-pro-exp-02-05:free",
                        "mistralai/mistral-7b-instruct:free",
                        "qwen/qwen-2-7b-instruct:free",
                        "microsoft/phi-3-mini-128k-instruct:free"
                    ]
                    try:
                        idx = free_models.index(self.model_name)
                        if idx < len(free_models) - 1:
                            self.model_name = free_models[idx + 1]
                            print(f"Model rate-limited/404, trying next free model: {self.model_name}")
                            continue
                        else:
                            print("Exhausted all free models. Breaking.")
                            break
                    except ValueError:
                        self.model_name = free_models[0]
                        print(f"Model rate-limited/404, trying a known free model: {self.model_name}")
                        continue

                if "Error code: 400" in error_str or ("Error code: 402" in error_str and "Prompt tokens limit exceeded" in error_str):
                    if 'Invalid max_tokens value' in error_str:
                        # Default to a more conservative max_tokens to avoid OpenRouter 402 errors
                        from src.utils.constants import HARD_MAX_TOKENS
                        self.generation_params['max_tokens'] = HARD_MAX_TOKENS
                        break
                    print("Context length exceeded. Removing the first assistant message to shorten the prompt.")

                    first_assistant_message_idx = -1
                    for i, message in enumerate(messages):
                        # drop the first user message
                        if i == 0 :
                            continue
                        if message["role"] == "user":
                            first_assistant_message_idx = i
                            break

                    if first_assistant_message_idx != -1:
                        messages.pop(first_assistant_message_idx)
                        continue
                    else:
                        print("No assistant message available to remove; skipping further retries for this model.")
                        break

                # Exponential backoff with jitter for rate-limit (429)
                # and transient server errors (500, 502, 503, 529).
                base_delay = min(2 ** attempt, 32)  # 1, 2, 4, 8, 16, 32
                jitter = random.uniform(0, base_delay * 0.5)
                delay = base_delay + jitter
                print(f"Retrying in {delay:.1f}s (attempt {attempt + 1}/{max_retries_per_model})")
                await asyncio.sleep(delay)


        raise Exception(f"All model attempts failed after retries. Last error: {last_exception}")
