"""
Functions which determine the next "best" guess given state of a mastermind
game.

The best move is defined by either those that produce the smallest worst case
number of guesses or those that reduce the average number of guesses.

Planned:
- In the case of minimizing worst case, if possible also minimize the
average as much as possible.
"""
from itertools import product, permutations
from game_interface import evaluate, mastermind_game


def remove_disallowed(code_set, guess):
    def check_code(code):
        return evaluate(code, guess[0]) == guess[1]
    code_set = set(filter(check_code, code_set))
    return code_set


def response_score_minimax(types, length, dup, guesses, remaining_codes=None):
    """
    (Donald Knuth's method)
    Minimize the worst case "response score". The response score is the number
    of codes remaining after making a guess and receiving a response. The score
    of any particular guess is the maximum of possible response scores.
    This will return allowed solutions whenever there are allowed solutions
    that fit the minimax criteria.

    types: number of peg types/colors allowed
    length: hidden code length
    dup: Weather or not duplicates are allowed in the hidden code
    guesses: list of previous guesses and evaluation

    Returns the minimax answer as well as the list of possible solutions prior
    to this answer.
    """
    if remaining_codes is None:
        if dup:
            remaining_codes = set(product(range(types), repeat=length))
        else:
            remaining_codes = set(permutations(range(types), length))

    for g in guesses:
        remaining_codes = remove_disallowed(remaining_codes, g)

    print(f'Number of possible hidden codes: {len(remaining_codes)}')

    # Find all values in the remaining codes
    if len(guesses) == 0:
        # With no guesses there is no difference between the possible values,
        # so pick some.
        values = set(range(min(length, types)))

        # Check if initial guess has been pre-computed
        # only includes some solutions that take longer to find.
        # Removing this check will result in same return.
        initial = {(9, 4, False): (0, 1, 2, 3),
                   (6, 4, True): (0, 0, 1, 1),
                   (7, 4, True): (0, 1, 2, 3),
                   (8, 4, True): (0, 1, 2, 3),
                   (9, 4, True): (0, 1, 2, 3),
                   (6, 5, False): (-1, 0, 1, 2, 3),
                   (7, 5, False): (0, 1, 2, 3, 4),
                   (4, 5, True): (0, 0, 0, 1, 2),
                   (5, 5, True): (0, 0, 1, 1, 2)}
        if (types, length, dup) in initial:
            return initial[(types, length, dup)], remaining_codes
    else:
        values = set()
        for c in remaining_codes:
            values |= set(c)
    # Add value which is certainly not in the code. There are cases this is used.
    values.add(-1)
    values = sorted(list(values))

    if dup:
        my_guesses = list(product(values, repeat=length))
    else:
        my_guesses = list(permutations(values, length))

    # Check worst case response for each guess and keep first lowest
    # Prefer those within possible solutions when they exist.
    best_score = len(remaining_codes)+1
    best_guess = None
    best_is_possible = False
    for g in my_guesses:
        g_is_possible = g in remaining_codes

        # Find score for this guess
        worst_score = 0
        for possible_hidden_code in remaining_codes:
            evaluation = evaluate(possible_hidden_code, g)
            score = len(remove_disallowed(remaining_codes, (g, evaluation)))

            worst_score = max(score, worst_score)
            if not (worst_score < best_score or (worst_score == best_score and g_is_possible and not best_is_possible)):
                break

        if worst_score < best_score or (worst_score == best_score and g_is_possible and not best_is_possible):
            best_score = worst_score
            best_guess = g
            best_is_possible = g_is_possible

    return best_guess, remaining_codes


def play_game(types, length, dup, solver):
    game = mastermind_game()
    game.change_settings(types, length, dup)
    remaining_codes = None
    guess_list = []

    last_eval = ()
    while last_eval != (1,)*length:
        best_guess, remaining_codes = solver(types, length, dup, guess_list, remaining_codes)
        last_eval = game.make_guess(best_guess)

        guess_list.append((best_guess, last_eval))

        print(best_guess, last_eval)


if __name__ == "__main__":
    play_game(7, 4, True, response_score_minimax)
