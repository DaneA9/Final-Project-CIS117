# Vocabulary Quest CIS 117 Final Project
# This file saves and loads results with SQLite. Each time someone finishes a quiz,
# the language, topic, vocabulary words, and score get saved as one row in the
# Results table so they can look back at them later.

import sqlite3

DB_NAME = "vocab_quest.db"


def create_table():
   """Create the Results table if it doesn't already exist."""
   con = sqlite3.connect(DB_NAME)
   cur = con.cursor()
   # IF NOT EXISTS keeps it from giving an error when the table is already there
   cur.execute("""CREATE TABLE IF NOT EXISTS Results (language text, topic text, words text, score int, total int)""")
   con.commit()
   con.close()


def save_results(language, topic, vocab, score, total):
   """Save the language, topic, vocab words, and quiz score as one row in the database."""
   # Turn the list of word dictionaries into one string, like "pan (bread), queso (cheese)"
   words = ""
   for item in vocab:
      if words != "":
         words += ", "
      words += item["word"] + " (" + item["translation"] + ")"

   con = sqlite3.connect(DB_NAME)
   cur = con.cursor()
   cur.execute("""INSERT INTO Results VALUES (?, ?, ?, ?, ?)""", (language, topic, words, score, total))
   # The row only gets saved after commit()
   con.commit()
   con.close()


def get_results():
   """Return every saved row from the Results table as a list of tuples."""
   con = sqlite3.connect(DB_NAME)
   cur = con.cursor()
   cur.execute("""SELECT * FROM Results""")
   results = cur.fetchall()
   con.close()
   return results


# This part only runs when I run database.py by itself, so I can test it
if __name__ == "__main__":
   create_table()
   test_vocab = [{"word": "pan", "translation": "bread"}, {"word": "queso", "translation": "cheese"}]
   save_results("Spanish", "food", test_vocab, 4, 5)
   for row in get_results():
      print(row)
