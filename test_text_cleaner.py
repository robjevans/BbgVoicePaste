from text_cleaner import clean_trading_text, format_raw_transcript


def test_clean_trading_text_examples():
    assert clean_trading_text("can do ninety nine point two five for twenty five million") == "Can do 99.25 for 25mm"
    assert clean_trading_text("ninety nine point five") == "99.5"
    assert clean_trading_text("for twenty five million") == "For 25mm"
    assert clean_trading_text("done at five point one two five percent") == "Done at 5.125%"
    assert clean_trading_text("plus forty eight") == "+48"
    assert clean_trading_text("offer one oh one point five") == "Offer 101.5"
    assert clean_trading_text("the bid is 92.4 million") == "The bid is 92.4mm"
    assert clean_trading_text("offer is 99.8 fm") == "Offer is 99.8mm"
    assert clean_trading_text("Okay sounds great. We'll offer 97.593.") == "Okay sounds great. We'll offer 97.593."
    assert clean_trading_text("and if we're 0.37") == "And if we're 0.37"
    assert clean_trading_text("That's what you can do.") == "That's what you can do."
    assert clean_trading_text("I'm not sure if we can do that.") == "I'm not sure if we can do that."


def test_format_raw_transcript_keeps_new_line_literal():
    assert format_raw_transcript("Please check this new line thanks") == "Please check this new line thanks"
    assert format_raw_transcript("Line one New Line line two") == "Line one New Line line two"
    assert format_raw_transcript("  keep   spacing simple  ") == "keep spacing simple"


def test_format_raw_transcript_beeps():
    assert format_raw_transcript("We can do 2.7 beeps.") == "We can do 2.7 bps."
    assert format_raw_transcript("That is one beep wide.") == "That is one bps wide."
    assert format_raw_transcript("The system beeps loudly.") == "The system bps loudly."


def test_format_raw_transcript_removes_period_from_number_only():
    assert format_raw_transcript("3.90.") == "3.90"
    assert format_raw_transcript("99.") == "99"
    assert format_raw_transcript("+48.") == "+48"
    assert format_raw_transcript("Offer is 3.90.") == "Offer is 3.90."


if __name__ == "__main__":
    test_clean_trading_text_examples()
    test_format_raw_transcript_keeps_new_line_literal()
    test_format_raw_transcript_beeps()
    test_format_raw_transcript_removes_period_from_number_only()
    print("text_cleaner tests passed")
