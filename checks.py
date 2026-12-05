from mailroom import count_subscribers, count_by_group, run_command, count_joined_since, next_send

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

# Step 4 rule (from the user):
# A subscriber joined "in the last N days" if joined_on is from (run date - N days) up to the run date.
# The day exactly N days back counts.
# The run date is passed in; the logic never reads today's date.
assert count_joined_since(PATH, "2026-11-20", 30) == 7

# Step 4 rule (from the user):
# The next send is the first Monday of the month after the run date.
assert next_send("2026-11-20") == "2026-12-07"
assert next_send("2026-12-07") == "2027-01-04"

# Step 5 rule (from the user):
# "next_send" returns "Next send: " + the next newsletter send date (first Monday of the month after the run date).
# The run date comes from "--run-date YYYY-MM-DD" on the command line.
# If "--run-date" is not given, it uses today's date from the machine.
assert run_command(["mailroom.py", "next_send", "--run-date", "2026-12-04"]) == "Next send: 2027-01-04"
assert run_command(["mailroom.py", "next_send", "--run-date", "2026-11-20"]) == "Next send: 2026-12-07"

# Step 6 rule (from the user):
# "subscribers --since-days N" returns "Joined in last N days: " + how many subscribers joined in the last N days.
# The run date comes from "--run-date YYYY-MM-DD"; if it is not given, it counts back from today's date.
# Plain "subscribers" with no "--since-days" stays "Total subscribers: 24".
assert run_command(["mailroom.py", "subscribers", "--since-days", "30", "--run-date", "2026-11-20"]) == "Joined in last 30 days: 7"
assert run_command(["mailroom.py", "subscribers", "--since-days", "60", "--run-date", "2026-11-20"]) == "Joined in last 60 days: 14"

print("All checks passed.")
