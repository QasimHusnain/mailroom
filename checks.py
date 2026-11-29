from mailroom import count_subscribers, count_by_group

PATH: str = "data/subscribers.csv"

# Expected answers from the user (own count of the CSV)
assert count_subscribers(PATH) == 24

groups: dict[str, int] = count_by_group(PATH)
assert groups["new-boiler-enquiry"] == 8
assert groups["landlord"] == 8
assert groups["annual-service"] == 8

print("All checks passed.")
