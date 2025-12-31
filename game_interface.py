from random import choice
import os
import platform
from time import sleep


def evaluate(hidden_code, guess):
    # First check for correct locations while tracking which values in the
    # hidden code are not yet matched.
    remaining_hidden = list(hidden_code)
    remaining_inds = []
    evaluation = []
    for ind, v in enumerate(guess):
        if hidden_code[ind] == v:
            evaluation.append(1)
            remaining_hidden.remove(v)
        else:
            remaining_inds.append(ind)

    for ind in remaining_inds:
        v = guess[ind]
        if v in remaining_hidden:
            evaluation.append(0)
            remaining_hidden.remove(v)

    return tuple(evaluation)


class mastermind_game:
    """
    Control setup, state update, and display of the game.

    Game state consists of settings (number of peg types, code length, and
    if duplicates are allowed), the hidden code, and previous guesses.

    The hidden code is a tuple of size code_length of integers from 0 to
    peg_types-1.
    guesses is a list of tuples of size 2. The first element is the guess code,
    which has the same parameters as the hidden code, and the second element is
    the evaluation of the guess code, which also has length code_length but
    consists of 0's and 1's in no particular order.

    The number of 1's in the evaluation corresponds to the number of values in
    the guess which are in the same location and value. 0's are same value but
    incorrect position.

    If there are duplicate values in the guess they cannot all result in 0's
    and 1's in the evaluation unless they correspond the same number of
    duplicate colors in the hidden code. e.g.
    hidden code: 0, 0, 1, 1
    guess      : 0, 0, 0, 1
    evaluation : (1, 1, 1)
    """
    def __init__(self):
        # Settings
        self.peg_types = 6
        self.code_length = 4
        self.duplicates = False  # Only affects hidden code

        # Prepare initial state
        self.hidden_code = None
        self.guesses = []
        self.initalize()

    def initalize(self):
        self.hidden_code = self.generate_code()
        self.guesses = []

    def change_settings(self, types=0, length=0, dup=None):
        prev_set = (self.peg_types, self.code_length, self.duplicates)

        if type(types) is not int:
            try:
                types = int(types)
            except ValueError:
                return 1, "Invalid peg types input"
        if not (1 < types <= 10):
            return 1, "Invalid number of peg types"
        self.peg_types = types

        if type(length) is not int:
            try:
                length = int(length)
            except ValueError:
                return 1, "Invalid length input"
        if not (1 < length <= 10):
            return 1, "Invalid length"
        self.code_length = length

        if not (type(dup) is bool or (dup.lower() in ['true', 'false', 't', 'f'])):
            return 1, "Duplicates must be True or False"

        if type(dup) is not bool:
            if 't' in dup.lower():
                dup = True
            else:
                dup = False

        self.duplicates = dup

        if not self.duplicates and (self.code_length > self.peg_types):
            # Reject settings change for not being possible
            self.peg_types, self.code_length, self.duplicates = prev_set
            return 1, "Impossible settings configuration"

        self.initalize()
        return 0, "OK"

    def generate_code(self):
        code_values = list(range(0, self.peg_types))

        hidden_code = []
        for i in range(self.code_length):
            p = choice(code_values)
            hidden_code.append(p)

            if not self.duplicates:
                code_values.remove(p)
        return tuple(hidden_code)

    # Guessing interface and evaluation
    def make_guess(self, guess):
        # Check guess is valid. Only invalid if length is wrong.
        if len(guess) != self.code_length:
            return None

        evaluation = evaluate(self.hidden_code, guess)

        self.guesses.append((guess, evaluation))
        return evaluation

    def evaluate(self, guess):
        # First check for correct locations while tracking which values in the
        # hidden code are not yet matched.
        remaining_hidden = list(self.hidden_code)
        remaining_inds = []
        evaluation = []
        for ind, v in enumerate(guess):
            if self.hidden_code[ind] == v:
                evaluation.append(1)
                remaining_hidden.remove(v)
            else:
                remaining_inds.append(ind)

        for ind in remaining_inds:
            v = guess[ind]
            if v in remaining_hidden:
                evaluation.append(0)
                remaining_hidden.remove(v)

        return tuple(evaluation)

    # Command-line interface
    def command_line_interface(self):
        """
        Interface requires method of showing and modifying settings
        as well as making guesses and showing the evaluations.
        """
        self.inital_interface_output()

        while True:
            user_input = input('>>> ')

            user_input = user_input.split(' ')
            if user_input[0] == 'q' or user_input[0] == 'quit' or user_input[0] == 'exit':
                break
            elif user_input[0] == 's':  # Settings check or change
                if len(user_input) == 1:
                    self.print_settings()
                elif len(user_input) == 4:
                    exit_code, err = self.change_settings(*user_input[1:])
                    if exit_code == 1:
                        print('Settings change failed:', err)
                else:
                    print(len(user_input))
                    print('Wrong number of inputs for settings change.')
            else:  # Code guess
                if len(user_input) != self.code_length:
                    print('Wrong number of inputs for guess.')
                    continue

                try:
                    guess_code = tuple([int(x) for x in user_input])
                except ValueError:
                    print('Code values should be integers')
                    continue

                # guess_code is valid, evaluate.
                evaluation = self.make_guess(guess_code)
                print(' '.join([str(x) for x in evaluation]))

                if guess_code == self.hidden_code:
                    print('Correct!')
                    sleep(2)
                    print('Resetting...')
                    sleep(3)

                    self.initalize()
                    print('New hidden code available.')
                    sleep(3)
                    self.inital_interface_output()

    def print_settings(self):
        print('Current settings')
        print(f'Peg types         : {self.peg_types}')
        print(f'Code length       : {self.code_length}')
        print(f'Duplicates allowed: {self.duplicates}')

    def inital_interface_output(self):
        # Clear command line
        system = platform.system()
        if system == 'Linux':
            os.system('clear')
        elif system == 'Windows':
            os.system('cls')

        print('Interface initialized')
        print('')
        print('To enter a code, input numbers 0 up to the number of peg types minus 1 separated by spaces.')
        print('Evaluation will be printed after. 1\'s for correct peg and location, 0\'s for other correct pegs.')
        print('')
        print('To check the current settings enter "s"')
        print('To modify settings enter "s" followed by the settings separated by spaces.')
        print('1. Number of peg types 2-10')
        print('2. Code length 2-10')
        print('3. If hidden code can have duplicates True/False')
        print('')
        print('Enter "q" to terminate.')
        print('')
        self.print_settings()


if __name__ == '__main__':
    g = mastermind_game()
    g.command_line_interface()
