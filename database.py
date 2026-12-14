# database.py
# Vocabulary Quest - CIS 117 Final Project
# This file saves and loads the quiz results with SQLite. Every time someone finishes
# a quiz, the language, topic, vocabulary words, and score are saved as one row in the
# Results table, so they can go back and look at how they did later.

import sqlite3

# This is the name of the database file. SQLite makes it the first time the app runs.
DB_NAME = "vocab_quest.db"


def create_table():
   """This function makes the Results table if it isn't already there."""
   con = sqlite3.connect(DB_NAME)
   cur = con.cursor()
   # I used IF NOT EXISTS because trying to make a table that's already there gives an error.
   cur.execute("""CREATE TABLE IF NOT EXISTS Results (language text, topic text, words text, score int, total int)""")
   con.commit()
   con.close()


def save_results(language, topic, vocab, score, total):
   """This function saves the language, topic, vocab words, and quiz score as one row in the database."""
   # The vocab is a list of dictionaries, so I turned it into one string to fit in a single column.
   # It ends up looking like "pan (bread), queso (cheese)".
   words = ""
   for item in vocab:
      # This adds a comma between words, but not before the first one.
      if words != "":
         words += ", "
      words += item["word"] + " (" + item["translation"] + ")"

   con = sqlite3.connect(DB_NAME)
   cur = con.cursor()
   cur.execute("""INSERT INTO Results VALUES (?, ?, ?, ?, ?)""", (language, topic, words, score, total))
   # The row doesn't actually get saved until commit() runs.
   con.commit()
   con.close()


def get_results():
   """This function returns every saved row from the Results table as a list of tuples."""
   con = sqlite3.connect(DB_NAME)
   cur = con.cursor()
   cur.execute("""SELECT * FROM Results""")
   results = cur.fetchall()
   con.close()
   return results


# This part only runs when I run database.py by itself. I used it to test that saving
# and loading worked before I connected it to the window.
if __name__ == "__main__":
   create_table()
   test_vocab = [{"word": "pan", "translation": "bread"}, {"word": "queso", "translation": "cheese"}]
   save_results("Spanish", "food", test_vocab, 4, 5)
   for row in get_results():
      print(row)
