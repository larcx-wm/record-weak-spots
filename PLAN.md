# Record what the model gets wrong

**Draft, written 28 December 2026. Nothing has been run.** The pass marks below are a first suggestion. Settle them, write "Frozen" with the time here, and only then look at any test result.

Status: Not started

## The question
Does giving a model's worst kinds of scenes a bigger share of the recording hours beat plain varied recording, or a person just choosing?

**Example.** A model is fine with normal grabs but bad with slips, so 40 of the next 100 recording hours go to slips and drops (made-up numbers).

## Before any code
1. Pick one openly released robot world model and one public real-robot dataset that includes failures. Nobody has checked which fits.
2. Work out the training cost of 12 runs before starting.

## The test
1. Set aside a neutral test portion first.
2. Score the model's errors by type of scene and action.
3. Pick the same number of hours four ways, retrain the same way on each, three repeats each.

What gets compared:
- **Even varied mix.**
- **Fixed rule:** extra contact and failed grabs, with no measuring.
- **A person's choice.**
- **Error-aimed:** more from the weak types.

Use recordings that already exist. That only stands in for making new ones, so a win still needs a small real-robot check.

## Pass marks (draft)
1. **Beats the free rule.** Error-aimed beats the fixed rule by more than the spread between repeats.
2. **Beats a person.** It also beats the person's choice.
3. **No damage.** It isn't worse on the scene types it took hours away from.

"Beats" means the 95% interval of the difference stays above zero, resampling whole recordings, not single attempts. Any miss is reported as a miss.

## It's wrong if
Error-aimed doesn't beat both the fixed rule and the person. In the one direct comparison found, in simulation, human play scored 0.362 and error-aimed 0.325.

## Where it can run
A small simulated version, yes. With a large released model it is at least 12 retraining runs, so probably a rented GPU. This is an estimate, not measured.

## Not checked yet
- Which dataset fits.
- Whether XDOF already sells this loop. Its page returned "not found".

## Changes after this was written
None yet. Log each one with the time and the reason.
