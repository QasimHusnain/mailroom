from mailroom import count_subscribers, count_by_group, run_command

PATH: str = "data/subscribers.csv"

# Expected answers from the user (own count of the CSV)
assert count_subscribers(PATH) == 24

groups: dict[str, int] = count_by_group(PATH)
assert groups["new-boiler-enquiry"] == 8
assert groups["landlord"] == 8
assert groups["annual-service"] == 8

# Step 3 rule (from the user):
# "subscribers" prints "Total subscribers: 24".
# No word after the file name prints nothing.
# Any other word prints "Unknown command".
# run_command gets the command-line words (like sys.argv) and returns the text to print.
assert run_command(["mailroom.py", "subscribers"]) == "Total subscribers: 24"
assert run_command(["mailroom.py"]) == ""
assert run_command(["mailroom.py", "hello"]) == "Unknown command"

# Step 3 Make rule (from the user):
# "groups" prints every group with its member count, one line each, in CSV order.
assert run_command(["mailroom.py", "groups"]) == "new-boiler-enquiry: 8\nlandlord: 8\nannual-service: 8"

print("All checks passed.")
