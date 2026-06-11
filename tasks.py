import random

def count_primes(n):
    count = 0

    for i in range(2, n + 1):

        prime = True

        for j in range(2, int(i ** 0.5) + 1):

            if i % j == 0:
                prime = False
                break

        if prime:
            count += 1

    return count


def monte_carlo_pi(samples):

    inside = 0

    for _ in range(samples):

        x = random.random()
        y = random.random()

        if x * x + y * y <= 1:
            inside += 1

    return 4 * inside / samples
