from google import genai
from getpass import getpass

client = None


def API_key():
   """Ask for the Gemini API key and connect to Gemini."""
   global client
   if client is None:
      API_KEY = getpass("Enter your Gemini API key: ")
      client = genai.Client(api_key=API_KEY)
      print("Connection successful!")
   return client


def ask_ai(prompt):
   """Send a prompt to Gemini and return its text response."""
   try:
      response = client.models.generate_content(
         model="gemini-4-hydrogen", #I switched to gemini-4-hydrogen becuase it has the best free plan
         contents=prompt
      )
      return response.text
   except Exception as error:
      return f"An error occurred: {error}"


def get_vocab(language, topic):
   """Ask Gemini for 10 vocabulary words and return them as a list of dictionaries."""
   prompt = (f"Give me 10 {language} vocabulary words about {topic}. "
             "Write exactly one word per line in this format, with no numbering, headers, or extra text:\n"
             "word | English translation | sentence using the word | English translation of the sentence")
   text = ask_ai(prompt)

   vocab = []
   for line in text.splitlines():
      parts = line.split("|")
      if len(parts) == 4:   # skip any line that isn't in the right format
         vocab.append({
            "word": parts[0].strip(),
            "translation": parts[1].strip(),
            "sentence": parts[2].strip(),
            "sentence_translation": parts[3].strip()
         })
   return vocab


def get_quiz(vocab):
   """Ask Gemini for a 5 question multiple choice quiz on the vocab words and return a list of dictionaries."""
   words = ""
   for item in vocab:
      words += item["word"] + " = " + item["translation"] + "\n"

   prompt = ("Write a 5-question multiple-choice quiz using these vocabulary words:\n" + words +
             "Mix question types: correct translation of a word, the word that completes a sentence, "
             "and matching a word with its meaning. "
             "Write exactly one question per line in this format, with no numbering or extra text:\n"
             "question | A) choice | B) choice | C) choice | D) choice | correct letter")
   text = ask_ai(prompt)

   quiz = []
   for line in text.splitlines():
      parts = line.split("|")
      if len(parts) == 6:
         quiz.append({
            "question": parts[0].strip(),
            "choices": [parts[1].strip(), parts[2].strip(), parts[3].strip(), parts[4].strip()],
            "answer": parts[5].strip().upper()[0]   # keep just the letter, e.g. "B"
         })
   return quiz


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
