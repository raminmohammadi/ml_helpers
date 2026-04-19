
# Directory Structure

**.github**
  * Contains all code for Github Actions, Pull Request templates and Dependabot alerting
  * `workflows`
    * `./tau-dependabot-new.yml` - Checks daily for fresh critical/high dependabot alerts within the last 24 hours and reports on Slack if found
    * `./tau-dependabot-techdebt.yml` - Checks weekly for existing critical/high dependabot alerts and reports on Slack
    * `.build.yml` - Builds Code on every branch push, checking for errors
    * `publish.yml` - Dispatch job for publishing.
          * builds
          * creates a new release in github with auto. release notes
          * bumps version in the repo
          * pushes to Artifact Registry
  * `./bin` - Supporting Code for Workflows
  
  * **Dependabots**
    * `./dependabot.yml` - Appropriate starter dependabot.yml
    * If multiple `dependabot*.yml` files exist, pick the one you want or create your own.  Then rename it to `dependabot.yml`

  * **pull_request_template.md**
    A starter Pull Request Template that will be used when your team creates PRs in your repo.  Modify as you see fit
  
**Existing Repos**
  1. Copy `./github` contents into your repo.
  2. Select the appropriate dependabot yml and rename it to `dependabot.yml`, then remove the other dependabot yml files
  3. Modify dependabot.yml replacing reviewers with the appropriate Github people or teams that will be assigned to review dependabot PRs.
  4. In the `./workflows` directory, modify the Slack Channel as your team sees fit.  Current Slack channel ids for the various teams can be found back in the Confluence documentation.
     
**New Repos**
  1.  Create using this Repo-Template when prompted in the Github UI, then follow the **Existing Repos** steps above skipping the first copy step.

**Other Notes**
  1.  If doing this is too much, you may try the automated [set_up_dependabot.sh](./bin/set_up_dependabot.sh) script.  **Please Read** it carefully before running it.  This script has been run for a handful of repos locally successfully, but is not apart of any CI/CD process.
  2.  Over time, you can modify the dependabot yml to suit your needs.
  3.  In the workflows, point to the appropriate Slack channel given the options and remove the other `SLACK_CHANNEL` entries.  
  4.  I should have it so that the Github Actions Slack App should be able to publish to your channel.  If it doesn't, you can use the Slack /invite commands to add the Github Actions app to your channel.  Consult an admin if questions.
  

  
