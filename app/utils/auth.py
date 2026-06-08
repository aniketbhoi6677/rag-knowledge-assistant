# Import the os module.
# os is used to interact with the operating system.
# Here, it is used to read environment variables from the .env file.
import os


# Import Header and HTTPException from FastAPI.
# Header is used to read values from request headers.
# HTTPException is used to return an error response when something is wrong.
from fastapi import Header, HTTPException


# Import load_dotenv from python-dotenv.
# load_dotenv loads variables from the .env file into the application.
from dotenv import load_dotenv


# Load environment variables from the .env file.
# After this line, values like API_KEY can be accessed using os.getenv().
load_dotenv()


# Define a function to verify the API key.
# This function will be used as a security check before allowing API access.
def verify_api_key(

    # Read the x-api-key value from the request header.
    # Header(None) means if the header is missing, the value will be None.
    # Example header:
    # x-api-key: aniket123
    x_api_key: str = Header(None)
):

    # Read the expected API key from the .env file.
    # Example in .env:
    # API_KEY=aniket123
    expected_api_key = os.getenv("API_KEY")

    # Compare the API key received from the request header
    # with the API key stored in the .env file.
    if x_api_key != expected_api_key:

        # If both keys do not match, stop the request.
        # HTTPException sends an error response to the client.
        raise HTTPException(

            # 401 means Unauthorized.
            # It tells the client that authentication failed.
            status_code=401,

            # Error message returned in the response body.
            detail="Invalid API Key"
        )

    # If the API key is correct, return True.
    # This means the user is allowed to access the protected API.
    return True