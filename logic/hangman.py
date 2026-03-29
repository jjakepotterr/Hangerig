import random

HANGMAN_PICS = [ '''
   +---+
       |
       |
       |
      ===''', '''
    +---+
    0  |
       |
       |
      ===''','''
    +---+
    0  |
    |  |
       |
      ===''', '''
    +---+
    0  |
   /|  |
       |
      ===''', '''
    +---+
    0  |
     /|\\ | 
       |
      ===''', '''
    +---+
    0  |
     /|\\ | 
   /   |
    +---+
      ===''', '''
    0  |
     /|\\ | 
     / \\ |
    +---+''']

words = 'ant baboon badger bat bear beaver camel cat clam cobra cougar coyote crow deer dog donkey duck eagle ferret fox frog goat goose hawk lion lizard llama mole monkey moose mouse mule newt otter owl panda parrot pigeon python rabbit ram rat raven rhino salmon seal shark sheep skunk sloth snake spider stork swan tiger toad trout turkey turtle weasel whale wolf wombat zebra'.split()

def getRandomWord(wordList):
    #This function returns a random string from the passed list of strings.
    wordIndex = random.randint(0, len(wordList) - 1)
    return wordList[wordIndex]

def displayBoard(missedLetters, correctLetters, secretWord):
    print(HANGMAN_PICS[len(missedLetters)])
    print()

    print('Missed letters:', end=' ')
    for letter in missedLetters:
        print(letter, end=' ')
    print()
    
    blanks = '_' * len(secretWord)

    for i in range(len(secretWord)): #Replace blanks with correctly guessed letters.
        if secretWord[i] in correctLetters:
            blanks = blanks[:i] + secretWord[i] + blanks[i+1:]

    for letter in blanks: #Show the secret word with spaces in between each letter.
        print(letter, end=' ')
    print()

def getGuess(alreadyGuessed):
    #Returns the letter the player entered. This function makes sure the player entered a single letter and not something else.
    while True:
        print('Guess a letter.')
        guess = input()
        guess = guess.lower()
        if len(guess) != 1:
            print('Please enter a single letter.')
        elif guess in alreadyGuessed:
            print('You have already guessed that letter. Choose again.')
        elif guess not in 'abcdefghijklmnopqrstuvwxyz':
            print('Please enter a LETTER.')
        else:
            return guess

def playAgain():
    #This function returns True if the player wants to play again, otherwise it returns False.
    print('Do you want to play again? (yes or no)')
    return input().lower().startswith('y')


def create_game_state(secret_word=None):
    if secret_word is None:
        secret_word = getRandomWord(words)

    return {
        'missedLetters': '',
        'correctLetters': '',
        'secretWord': secret_word,
        'gameIsDone': False,
        'didWin': False,
    }


def get_masked_word(secret_word, correct_letters):
    masked = []
    for letter in secret_word:
        if letter in correct_letters:
            masked.append(letter)
        else:
            masked.append('_')
    return ' '.join(masked)


def _did_win(secret_word, correct_letters):
    for letter in secret_word:
        if letter not in correct_letters:
            return False
    return True


def get_game_payload(state, message=''):
    return {
        'missedLetters': list(state['missedLetters']),
        'correctLetters': list(state['correctLetters']),
        'maskedWord': get_masked_word(state['secretWord'], state['correctLetters']),
        'hangmanPic': HANGMAN_PICS[len(state['missedLetters'])],
        'remainingGuesses': (len(HANGMAN_PICS) - 1) - len(state['missedLetters']),
        'gameIsDone': state['gameIsDone'],
        'didWin': state['didWin'],
        'message': message,
    }


def make_guess(state, guess):
    guess = (guess or '').lower().strip()
    already_guessed = state['missedLetters'] + state['correctLetters']

    if len(guess) != 1:
        return get_game_payload(state, 'Please enter a single letter.')
    if guess in already_guessed:
        return get_game_payload(state, 'You have already guessed that letter.')
    if guess not in 'abcdefghijklmnopqrstuvwxyz':
        return get_game_payload(state, 'Please enter a letter from A to Z.')

    if state['gameIsDone']:
        return get_game_payload(state, 'Game is already over. Start a new game.')

    if guess in state['secretWord']:
        state['correctLetters'] += guess
        if _did_win(state['secretWord'], state['correctLetters']):
            state['gameIsDone'] = True
            state['didWin'] = True
            return get_game_payload(state, f'You won! The word was "{state["secretWord"]}".')
        return get_game_payload(state, 'Correct guess!')

    state['missedLetters'] += guess
    if len(state['missedLetters']) >= len(HANGMAN_PICS) - 1:
        state['gameIsDone'] = True
        state['didWin'] = False
        return get_game_payload(state, f'You lost. The word was "{state["secretWord"]}".')

    return get_game_payload(state, 'Wrong guess.')


def run_cli_game():
    print('H A N G M A N')
    state = create_game_state()

    while True:
        displayBoard(state['missedLetters'], state['correctLetters'], state['secretWord'])

        guess = getGuess(state['missedLetters'] + state['correctLetters'])
        make_guess(state, guess)

        if state['gameIsDone']:
            if state['didWin']:
                print('Yes! The secret word is "' + state['secretWord'] + '"! You have won!')
            else:
                displayBoard(state['missedLetters'], state['correctLetters'], state['secretWord'])
                print('You have run out of guesses!\nAfter ' + str(len(state['missedLetters'])) + ' missed guesses and ' + str(len(state['correctLetters'])) + ' correct guesses, the word was "' + state['secretWord'] + '"')

            if playAgain():
                state = create_game_state()
            else:
                break

if __name__ == '__main__':
    run_cli_game()

