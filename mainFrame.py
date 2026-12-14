# mainFrame.py
# Danelingo - CIS 117 Final Project
# This file builds the window for the app with tkinter, and it's the file I run to
# start the app. It uses the functions in Gemini.py to get the words and the quiz, and
# the functions in database.py to save and load the results.

from tkinter import *
from Gemini import API_key, get_vocab, get_quiz
from database import create_table, save_results, get_results


def grade_quiz(quiz, user_answers):
   """This function compares the user's answers to the correct ones and returns how many they got right."""
   score = 0
   # This goes through each question and adds 1 to the score if the letters match.
   for i in range(len(quiz)):
      if user_answers[i].strip().upper() == quiz[i]["answer"]:
         score += 1
   return score


class Window():
  def __init__(self):
      """This sets up the window with the entry boxes, buttons, and output box."""
      self.window = Tk()
      self.window.configure(background='light blue')
      self.window.title("Danelingo")

      # These hold the words and the quiz, so the other buttons can use them later.
      self.vocab = []
      self.quiz = []

      # These are the boxes for the language and topic.
      Label(self.window, text="Enter language: ", bg="light blue").grid(row=1, column=7, sticky=W)
      self.language_entry = Entry(self.window, width=20, bg="white", fg="black", insertbackground="black")
      self.language_entry.grid(row=2, column=7, sticky=W)
      Label(self.window, text="Enter topic: ", bg="light blue").grid(row=3, column=7, sticky=W)
      self.topic_entry = Entry(self.window, width=20, bg="white", fg="black", insertbackground="black")
      self.topic_entry.grid(row=4, column=7, sticky=W)

      # These are the main buttons, and each one runs its own handle function.
      Button(self.window, text="Learn Words", width=12, command=self.handle_learn).grid(row=5, column=7, sticky=W)
      Button(self.window, text="Take Quiz", width=12, command=self.handle_quiz).grid(row=6, column=7, sticky=W)
      Button(self.window, text="View Results", width=12, command=self.handle_results).grid(row=7, column=7, sticky=W)

      # This is where the user types their quiz answers.
      Label(self.window, text="Quiz answers (example: A, B, C, D, A): ", bg="light blue").grid(row=8, column=7, sticky=W)
      self.answer_entry = Entry(self.window, width=20, bg="white", fg="black", insertbackground="black")
      self.answer_entry.grid(row=9, column=7, sticky=W)
      Button(self.window, text="Submit Answers", width=12, command=self.handle_submit).grid(row=10, column=7, sticky=W)

      # This is the output box where everything gets shown.
      self.output = Text(self.window, width=75, height=25, wrap=WORD, bg="light blue", fg="black")
      self.output.grid(row=11, column=7, columnspan=2, sticky=W)
      self.window.mainloop()

  def handle_learn(self):
      """This gets 10 vocab words from Gemini and shows them in the output box."""
      language = self.language_entry.get()
      topic = self.topic_entry.get()
      self.output.delete(1.0, END)
      # If either box is empty, I show a message instead of sending a blank request to Gemini.
      if language == "" or topic == "":
         self.output.insert(END, "Please enter a language and a topic first.")
         return

      self.vocab = get_vocab(language, topic)
      # If the list is empty, Gemini didn't use the format I asked for.
      if len(self.vocab) == 0:
         self.output.insert(END, "Gemini didn't send the words back in the right format. Try again.")
         return

      for item in self.vocab:
         self.output.insert(END, item["word"] + " - " + item["translation"] + "\n")
         self.output.insert(END, "   " + item["sentence"] + "\n")
         self.output.insert(END, "   " + item["sentence_translation"] + "\n\n")

  def handle_quiz(self):
      """This gets a quiz from Gemini based on the vocab words and shows the questions."""
      self.output.delete(1.0, END)
      # The quiz is made from the vocab words, so they have to click Learn Words first.
      if len(self.vocab) == 0:
         self.output.insert(END, "Click Learn Words before taking the quiz.")
         return

      self.quiz = get_quiz(self.vocab)
      if len(self.quiz) == 0:
         self.output.insert(END, "Gemini didn't send the quiz back in the right format. Try again.")
         return

      for i in range(len(self.quiz)):
         self.output.insert(END, str(i + 1) + ". " + self.quiz[i]["question"] + "\n")
         for choice in self.quiz[i]["choices"]:
            self.output.insert(END, "   " + choice + "\n")
         self.output.insert(END, "\n")

  def handle_submit(self):
      """This grades the answers, shows the correct ones and the score, and saves the results."""
      self.output.delete(1.0, END)
      if len(self.quiz) == 0:
         self.output.insert(END, "Click Take Quiz first.")
         return

      # This splits "A, B, C, D, A" into a list of 5 answers. The extra spaces get removed later with strip().
      answers = self.answer_entry.get().split(",")
      # This checks that they typed the same number of answers as there are questions.
      if len(answers) != len(self.quiz):
         self.output.insert(END, "Please enter " + str(len(self.quiz)) + " answers separated by commas.")
         return

      score = grade_quiz(self.quiz, answers)
      for i in range(len(self.quiz)):
         self.output.insert(END, str(i + 1) + ". Your answer: " + answers[i].strip().upper())
         self.output.insert(END, "   Correct answer: " + self.quiz[i]["answer"] + "\n")
      self.output.insert(END, "\nFinal score: " + str(score) + " / " + str(len(self.quiz)))

      # After showing the score, I save everything to the database.
      save_results(self.language_entry.get(), self.topic_entry.get(), self.vocab, score, len(self.quiz))
      self.output.insert(END, "\nYour results were saved.")

  def handle_results(self):
      """This loads every saved result from the database and shows it."""
      self.output.delete(1.0, END)
      results = get_results()
      if len(results) == 0:
         self.output.insert(END, "No saved results yet.")
         return

      # Each row comes back as a tuple in this order: language, topic, words, score, total.
      for row in results:
         self.output.insert(END, row[0] + " - " + row[1] + ": " + str(row[3]) + " / " + str(row[4]) + "\n")
         self.output.insert(END, "Words: " + row[2] + "\n\n")


if __name__ == "__main__":
    # The API key is asked for in the terminal before the window opens.
    API_key()
    # This makes sure the Results table is there before anything gets saved.
    create_table()
    main_window = Window()
