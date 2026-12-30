"""Understanding 103 Packages, chapter 14: simplydata and R: Bayesian answers
Program 2 of 2: Bayesian models

What these R packages are for: These R packages give Bayesian answers: instead of a p-value, how much more the
data support one idea than another, and a range where the true value probably lies, with the prior written
out.

What this program does: It fits Bayesian models, also for pupils in schools, and checks them against the data
and against the priors.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_bayesian/02_bayesian_models.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table school: 180 made-up pupils in 12 schools, with their hours of study, sleep,
# marks and days away from school.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("school")
table.show_first_rows(3)

# ---- Step 2: A Bayesian model
# The model is fitted by drawing many likely values of each effect. Each effect gets a credible interval, and
# the priors are printed.
# R (rstanarm, rstan, posterior) job: Bayesian regression with Stan (stan_glm).
table.explain("marks", using=["hours", "breakfast"], test_method="bayesian")

# ---- Step 3: A Bayesian model for pupils in schools
# grouped_by= gives each school its own level, as in a mixed model, now with Bayesian answers.
# R (rstanarm, rstan, posterior) job: a Bayesian mixed model (stan_glmer).
table.explain("marks", using=["hours"], grouped_by="school", test_method="bayesian")

# ---- Step 4: Check a Bayesian model
# The model makes many new sets of marks. If they look like the real marks, the check shows no clear misfit.
# R (rstanarm, rstan, posterior) job: the posterior predictive check (pp_check).
check = table.check_model_of("marks", using=["hours", "breakfast"], test_method="bayesian")
check.save("predictive_check.png")

# ---- Step 5: Check the priors before the data
# show="prior check" makes marks from the priors alone. Marks go from 0 to 100, but the picture also has marks
# far below 0 and above 100, so these wide default priors do not know what a mark can be. With 180 pupils the
# data count far more than the priors; with few rows they would not.
# R (rstanarm, posterior) job: the prior predictive check (stan_glm with prior_PD).
prior = table.check_model_of("marks", using=["hours", "breakfast"], test_method="bayesian",
                             show="prior check")
prior.save("prior_check.png")


# ---- What you learned
# You can fit a Bayesian model, with groups too, read its credible intervals and priors, and check the model
# and its priors with new made-up data.
