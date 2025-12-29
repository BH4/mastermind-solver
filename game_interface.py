from random import choice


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
    consists of 0's and 1's in sorted order.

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
        #
        self.hidden_code = None
        self.guesses = []
        self.initalize()

    def initalize(self):
        self.hidden_code = self.generate_code()
        self.guesses = []

    def change_settings(self, types=0, length=0, dup=None):
        prev_set = (self.peg_types, self.code_length, self.duplicates)

        if 1 < types <= 10:
            self.peg_types = types

        if 1 < length <= 10:
            self.code_length = length

        if type(dup) is bool:
            self.duplicates = dup

        if not self.duplicates and (self.code_length > self.peg_types):
            # Reject settings change for not being possible
            self.peg_types, self.code_length, self.duplicates = prev_set
            return 0

        self.initalize()
        return 1

    def generate_code(self):
        code_values = list(range(0, self.peg_types))

        hidden_code = []
        for i in range(self.code_length):
            p = choice(code_values)
            hidden_code.append(p)

            if not self.duplicates:
                code_values.remove(p)
        return hidden_code


if __name__ == '__main__':
    g = mastermind_game()
    g.change_settings(types=10, length=5, dup=True)
    print(g.hidden_code)
