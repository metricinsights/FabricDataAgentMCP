import time
import uuid
import asyncio

import msal
from openai import AsyncOpenAI


PROGRESS_CHECK_INTERVAL = 1.5

tokens = dict()


def get_token(azure_client_id, azure_client_secret, azure_tenant_id) -> str:
    global tokens
    token_credentials_hash = hash(f"{azure_client_id} {azure_client_secret} {azure_tenant_id}")
    access_token, token_exp = tokens.get(token_credentials_hash, (None, 0))
    if token_exp < time.time() or not access_token:
        app = msal.ConfidentialClientApplication(
            client_id=azure_client_id,
            client_credential=azure_client_secret,
            authority=f"https://login.microsoftonline.com/{azure_tenant_id}"
        )
        token = app.acquire_token_for_client(scopes=["https://api.fabric.microsoft.com/.default"])

        if "access_token" not in token:
            raise RuntimeError(f"Token error: {token.get('error')}: {token.get('error_description')}")

        access_token = token["access_token"]
        token_exp = time.time() + token["expires_in"]
        tokens[token_credentials_hash] = (access_token, token_exp)

    return access_token


async def direct_ask_fabric_data_agent(
        question: str,
        data_agent_url: str,
        token: str,
        timeout: int = 120
) -> str:
    if not question.strip():
        raise ValueError("Question cannot be empty")

    print(f"\n❓ Asking: {question}")

    try:
        client = AsyncOpenAI(
            api_key="",  # Not used - we use Bearer token
            base_url=data_agent_url,
            timeout=timeout,
            default_query={"api-version": "2024-05-01-preview"},
            default_headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
                "ActivityId": str(uuid.uuid4())
            }
        )

        # Create assistant without specifying model or instructions
        assistant = await client.beta.assistants.create(model="not used")

        # Create thread and send message
        thread = await client.beta.threads.create()
        await client.beta.threads.messages.create(
            thread_id=thread.id,
            role="user",
            content=question
        )

        # Start the run
        run = await client.beta.threads.runs.create(
            thread_id=thread.id,
            assistant_id=assistant.id
        )

        # Monitor the run with timeout
        start_time = time.time()
        while run.status in ["queued", "in_progress"]:
            if time.time() - start_time > timeout:
                print(f"⏰ Request timed out after {timeout} seconds")
                break

            print(f"⏳ Status: {run.status}")
            await asyncio.sleep(PROGRESS_CHECK_INTERVAL)  # Non-blocking sleep

            run = await client.beta.threads.runs.retrieve(
                thread_id=thread.id,
                run_id=run.id
            )

        print(f"✅ Final status: {run.status}")

        # Get the response messages
        messages_response = await client.beta.threads.messages.list(
            thread_id=thread.id,
            order="asc"
        )

        # Extract assistant responses from the messages.data list
        responses = []
        messages_list = messages_response.data if hasattr(messages_response, 'data') else messages_response

        for msg in messages_list:
            if not hasattr(msg, 'role'):
                print(f"⚠️ Warning: message object has no 'role' attribute: {type(msg)}")
                continue

            if msg.role == "assistant":
                try:
                    content = msg.content[0]
                    # Handle different content types safely
                    if hasattr(content, 'text'):
                        text_content = getattr(content, 'text', None)
                        if text_content is not None and hasattr(text_content, 'value'):
                            responses.append(text_content.value)
                        elif text_content is not None:
                            responses.append(str(text_content))
                        else:
                            responses.append(str(content))
                    else:
                        responses.append(str(content))
                except (IndexError, AttributeError) as e:
                    print(f"⚠️ Warning: Could not parse message content: {e}")
                    responses.append(str(msg.content))

        # Clean up resources
        try:
            await client.beta.threads.delete(thread_id=thread.id)
        except Exception as cleanup_error:
            print(f"⚠️ Cleanup warning: {cleanup_error}")

        # Return the response
        if responses:
            return "\n".join(responses)
        else:
            return "No response received from the data agent."

    except Exception as e:
        print(f"❌ Error calling data agent: {e}")
        return f"Error: {e}"

