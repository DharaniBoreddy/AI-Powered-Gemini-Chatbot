

import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GEMINI_API_KEY")

print("API key loaded:", bool(api_key))

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing in .env file")


# Initialize Gemini client
client = genai.Client(api_key=api_key)


# Generate AI response
def generate_response(messages):

    try:

        conversation = []

        # Convert conversation history
        for message in messages:

            role = (
                "user"
                if message["role"] == "user"
                else "model"
            )

            conversation.append({
                "role": role,
                "parts": [
                    {"text": message["content"]}
                ]
            })

        # Send request to Gemini
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=conversation
        )

        # Check response
        if not response.text:
            raise ValueError("Gemini returned an empty response")

        print("Gemini response generated successfully")

        return response.text

    except Exception as e:

        print("Actual Gemini API Error:", repr(e))

        raise

if __name__ == "__main__":

    try:

        response = generate_response([
            {
                "role": "user",
                "content": "Hello, explain Python."
            }
        ])

        print("\nGemini Answer:")
        print(response)

    except Exception as e:

        print("\nTest Failed:")
        print(repr(e))

    
    

