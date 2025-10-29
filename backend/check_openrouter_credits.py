"""Module for checking OpenRouter API credits."""

import json
import os

import dotenv
import requests

dotenv.load_dotenv("../.env")  # Load environment variables from .env file
# Set your OpenRouter API key
api_key = os.getenv("OPENROUTER_API_KEY")


def check_openrouter_credits() -> None:
    """Check OpenRouter API credits and display the information."""
    # Set your OpenRouter API key
    if not api_key:
        print(
            "Error: Please set your OpenRouter API key in the "
            "OPENROUTER_API_KEY environment variable"
        )
        print("or update the api_key variable in this script.")
        return

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    try:
        print("Checking OpenRouter API credits...")

        # Make the API request
        response = requests.get(
            "https://openrouter.ai/api/v1/credits", headers=headers, timeout=10
        )

        # Check if request was successful
        response.raise_for_status()

        # Parse JSON response
        data = response.json()

        # Display the information
        print("\n" + "=" * 50)
        print("OPENROUTER API CREDITS INFORMATION")
        print("=" * 50)

        if "data" in data:
            credits_data = data["data"]
            print(f"Credits Data: {credits_data}")
        else:
            print("Raw Response:")
            print(json.dumps(data, indent=2))

        # If there are additional fields, display them
        for key, value in data.items():
            if key != "data":
                print(f"{key.title()}: {value}")

        print("=" * 50)

    except requests.exceptions.Timeout:
        print("Error: Request timed out. Please check your internet connection.")
    except requests.exceptions.ConnectionError:
        print(
            "Error: Unable to connect to OpenRouter API. Please check your internet connection."
        )
    except requests.exceptions.HTTPError as e:
        print(f"Error: HTTP {response.status_code} - {e}")
        if response.status_code == 401:
            print("This usually means your API key is invalid or expired.")
        elif response.status_code == 429:
            print("Rate limit exceeded. Please wait before making another request.")
    except requests.exceptions.RequestException as e:
        print(f"Error making API request: {e}")
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON response: {e}")
        print(f"Raw response: {response.text}")
    except Exception as e:
        print(f"Unexpected error: {e}")


def main():
    """Main function."""
    print("OpenRouter API Credits Checker")
    print("Python version - Cross-platform compatible")
    print()

    check_openrouter_credits()


if __name__ == "__main__":
    main()
