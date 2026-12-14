# Gemini.py
# Vocabulary Quest - CIS 117 Final Project
# This file has all the functions that talk to the Gemini API. It connects to Gemini
# with my API key, asks it for vocabulary words and quiz questions, and turns the
# text it sends back into lists and dictionaries so the rest of the app can use them.

from google import genai
from getpass import getpass

# The client starts as None until I connect with my API key.
client = None


def API_key():
   """This function asks for my Gemini API key and connects to Gemini."""
   global client
   # I only ask for the key the first time, since after that the client is already set up.
   if client is None:
      API_KEY = getpass("Enter your Gemini API key: ")
      client = genai.Client(api_key=API_KEY)
      print("Connection successful!")
   return client


def ask_ai(prompt):
   """This function sends a prompt to Gemini and returns the text it sends back."""
   # The try and except keeps the app from crashing if something goes wrong with Gemini.
   try:
      response = client.models.generate_content(
         model="gemini-4-hydrogen", #I switched to gemini-4-hydrogen becuase it has the best free plan
         contents=prompt
      )
      return response.text
   except Exception as error:
      return f"An error occurred: {error}"


def get_vocab(language, topic):
   """This function asks Gemini for 10 vocabulary words and returns them as a list of dictionaries."""
   # Gemini just sends back plain text, so I tell it to put a | between each part.
   # That way I can split every line into 4 pieces.
   prompt = f"Give me 10 {language} vocabulary words about {topic}. "
   prompt += "Write one word per line with no numbering or extra text, in this format: "
   prompt += "word | English translation | sentence using the word | English translation of the sentence"
   text = ask_ai(prompt)

   vocab = []
   for line in text.split("\n"):
      parts = line.split("|")
      # I skip any line that doesn't have all 4 parts, like a blank line or a title Gemini added.
      if len(parts) == 4:
         word = {}
         word["word"] = parts[0].strip()
         word["translation"] = parts[1].strip()
         word["sentence"] = parts[2].strip()
         word["sentence_translation"] = parts[3].strip()
         vocab.append(word)
   return vocab


def get_quiz(vocab):
   """This function asks Gemini for a 5 question multiple choice quiz on the vocab words and returns it as a list of dictionaries."""
   # I put all 10 words and their translations into one string so Gemini knows what to quiz on.
   words = ""
   for item in vocab:
      words += item["word"] + " = " + item["translation"] + "\n"

   prompt = "Write a 5 question multiple choice quiz using these vocabulary words:\n" + words
   prompt += "Mix the questions between picking the correct translation, picking the word that completes a sentence, "
   prompt += "and matching a word with its meaning. "
   prompt += "Write one question per line with no numbering or extra text, in this format: "
   prompt += "question | A) choice | B) choice | C) choice | D) choice | correct letter"
   text = ask_ai(prompt)

   quiz = []
   for line in text.split("\n"):
      parts = line.split("|")
      # Each question line should have 6 parts, which are the question, the 4 choices, and the answer.
      if len(parts) == 6:
         question = {}
         question["question"] = parts[0].strip()
         question["choices"] = [parts[1].strip(), parts[2].strip(), parts[3].strip(), parts[4].strip()]
         # I make the answer uppercase so it matches the letters the user types in.
         question["answer"] = parts[5].strip().upper()
         quiz.append(question)
   return quiz


# This part only runs when I run Gemini.py by itself. I used it to test that Gemini
# was sending the words and quiz back correctly before I connected it to the window.
if __name__ == "__main__":
   API_key()
   vocab = get_vocab("Spanish", "food")
   for item in vocab:
      print(item["word"], "-", item["translation"])
      print("   ", item["sentence"], "-", item["sentence_translation"])

   quiz = get_quiz(vocab)
   for q in quiz:
      print("\n" + q["question"])
      for choice in q["choices"]:
         print("   " + choice)
      print("Correct answer:", q["answer"])
