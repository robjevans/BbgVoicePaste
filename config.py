HOTKEY = "F2"

SAMPLE_RATE = 16000
CHANNELS = 1

RESTORE_CLIPBOARD = True
CLIPBOARD_RESTORE_DELAY_SECONDS = 0.5

MIN_RECORDING_SECONDS = 0.5
MAX_RECORDING_SECONDS = 120

TEMP_WAV_PREFIX = "bloomberg_voice_paste_"

# "auto" tries local Whisper first, then SpeechRecognition. Use "whisper" to
# require local Whisper, or "speech_recognition" to skip Whisper.
TRANSCRIPTION_ENGINE = "whisper"

# "tiny" is faster for quick desk testing. Change to "base" or "small" for
# better accuracy once the workflow is comfortable.
WHISPER_MODEL = "base"
WHISPER_LANGUAGE = "en"

# Domain context passed to Whisper to improve trading-desk transcription.
# Keep this as examples and vocabulary, not formatting instructions.
WHISPER_INITIAL_PROMPT = (
    "Bloomberg trading desk voice dictation for CIBC Government Solutions Group, GSG. "
    "This is a derivatives trading desk for the government finance team. "
    "Common products and topics include derivatives, swaps, interest rate swaps, cross-currency swaps, "
    "cross currency basis, OIS, FVA, CVA, XVA, CSA, valuation, Sovereigns, Supranationals, Agencies, SSA. "
    "Currencies are used frequently: CAD, USD, GBP, CHF, EUR, JPY, AUD, NZD. "
    "Beeps means bps. "
    "Common trading words and phrases include bid, offer, done, can do, fill or kill, cover, price, spread, yield, coupon, "
    "basis points, bps, Treasury, curve, new issue, axe, axes, inquiry, order, fill, allocation, "
    "origination, syndication, "
    "mm, %, par, premium, discount. "
    "Use mm for million and % for percent. "
    "Examples: We'll offer 97.593. Our bid is 92.3. Offer is 2.7 bps. Fill or kill. We can do 25mm. Done at 5.125%. "
    "Please check the bid. Tell me what your offer is."
)

# If True, load the transcription model in a background thread at startup so
# the first recording usually processes faster.
PRELOAD_TRANSCRIBER = True
