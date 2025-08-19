from .models import AllScores, AssessmentScore

# Note: The text of these questions is for system reference.
# The AI will use empathetic, rephrased versions in conversation.

PHQ9_QUESTIONS = {
    "phq9_1": "Little interest or pleasure in doing things",
    "phq9_2": "Feeling down, depressed, or hopeless",
    "phq9_3": "Trouble falling or staying asleep, or sleeping too much",
    "phq9_4": "Feeling tired or having little energy",
    "phq9_5": "Poor appetite or overeating",
    "phq9_6": "Feeling bad about yourself - or that you are a failure or have let yourself or your family down",
    "phq9_7": "Trouble concentrating on things, such as reading the newspaper or watching television",
    "phq9_8": "Moving or speaking so slowly that other people could have noticed. Or the opposite - being so fidgety or restless that you have been moving around a lot more than usual",
    "phq9_9": "Thoughts that you would be better off dead, or of hurting yourself",
}

GAD7_QUESTIONS = {
    "gad7_1": "Feeling nervous, anxious, or on edge",
    "gad7_2": "Not being able to stop or control worrying",
    "gad7_3": "Worrying too much about different things",
    "gad7_4": "Trouble relaxing",
    "gad7_5": "Being so restless that it is hard to sit still",
    "gad7_6": "Becoming easily annoyed or irritable",
    "gad7_7": "Feeling afraid, as if something awful might happen",
}

BDI_QUESTIONS = {
    "bdi_1": "Sadness",
    "bdi_2": "Pessimism",
    "bdi_3": "Past Failure",
    "bdi_4": "Loss of Pleasure",
    "bdi_5": "Guilty Feelings",
    "bdi_6": "Punishment Feelings",
    "bdi_7": "Self-Dislike",
    "bdi_8": "Self-Criticalness",
    "bdi_9": "Suicidal Thoughts or Wishes",
    "bdi_10": "Crying",
    "bdi_11": "Agitation",
    "bdi_12": "Loss of Interest",
    "bdi_13": "Indecisiveness",
    "bdi_14": "Worthlessness",
    "bdi_15": "Loss of Energy",
    "bdi_16": "Changes in Sleeping Pattern",
    "bdi_17": "Irritability",
    "bdi_18": "Changes in Appetite",
    "bdi_19": "Concentration Difficulty",
    "bdi_20": "Tiredness or Fatigue",
    "bdi_21": "Loss of Interest in Sex",
}

HAMD_QUESTIONS = {
    "hamd_1": "Depressed Mood",
    "hamd_2": "Feelings of Guilt",
    "hamd_3": "Suicide",
    "hamd_4": "Insomnia: Early",
    "hamd_5": "Insomnia: Middle",
    "hamd_6": "Insomnia: Late",
    "hamd_7": "Work and Activities",
    "hamd_8": "Retardation (slowness of thought and speech; impaired ability to concentrate)",
    "hamd_9": "Agitation",
    "hamd_10": "Anxiety: Psychic",
    "hamd_11": "Anxiety: Somatic",
    "hamd_12": "Somatic Symptoms: Gastrointestinal",
    "hamd_13": "Somatic Symptoms: General",
    "hamd_14": "Genital Symptoms (loss of libido)",
    "hamd_15": "Hypochondriasis",
    "hamd_16": "Loss of Weight",
    "hamd_17": "Insight (awareness of being depressed)",
}


def initialize_scores() -> AllScores:
    """
    Creates an AllScores object with all questions initialized with a score of 0.
    """
    scores = AllScores()
    for key, question in PHQ9_QUESTIONS.items():
        scores.phq9[key] = AssessmentScore(question=question)
    for key, question in GAD7_QUESTIONS.items():
        scores.gad7[key] = AssessmentScore(question=question)
    for key, question in BDI_QUESTIONS.items():
        scores.bdi[key] = AssessmentScore(question=question)
    for key, question in HAMD_QUESTIONS.items():
        scores.hamd[key] = AssessmentScore(question=question)
    return scores