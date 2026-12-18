# Runbook: Deploy the FastAPI service with GitOps

## Purpose

This runbook deploys the FastAPI service the same way every time.

Every deploy goes through Git only.

No manual kubectl apply is used to force a deploy.

## Who this is for

This runbook is for the service team that owns this pipeline.

It is also for the next person who has to deploy or roll back this service without the author.

## Prerequisites

TODO: Fill in the cluster name after the setup check.

TODO: Fill in the Argo CD URL after the setup check.

TODO: Fill in the registry name after the first image push.

The tools used are Positron, Docker, kubectl, k3d, Argo CD, and Kustomize.

The workflow pushes the image with its built-in short-lived token, so no long-lived credential is stored anywhere. Argo CD deploys from Git, so the workflow never touches the cluster.

## 1. Check the pipeline

TODO: Write the workflow file path here.

TODO: Write the job names here: test, build, scan.

TODO: Write what a green run looks like here.

## 2. Run the tests

TODO: Write the test command here.

TODO: Write the expected result here.

## 3. Run the secret scan

TODO: Write the scan command here.

TODO: Write the expected result here: exit 0, no findings shown.

TODO: Write what happens when the scan fails: the deploy is skipped.

## 4. Prove the scanner binary

TODO: Write the RUNNER_TEMP binary path here.

TODO: Write the adversarial PATH test here: competing binary first on PATH, exit 42.

TODO: Write the passing result here: competing binary removed, run passes.

## 5. Build the image

TODO: Write the multi-stage build command here.

TODO: Write how to confirm the slim runtime stage is used.

TODO: Write the docker images comparison here: single-stage size and multi-stage size.

## 6. Scan the image

TODO: Write the image scan command here.

TODO: Write the expected result here: zero CRITICAL findings.

## 7. Deploy with GitOps

TODO: Write the Kustomize overlay paths here: staging and production.

TODO: Write the Argo CD Application name here.

TODO: Write how to confirm the sync here: Synced and Healthy.

## 8. Confirm the rollout

TODO: Write how to confirm the new image version is running.

TODO: Write the health endpoint here and its expected result: 200.

## 9. Roll back

TODO: Write the rollback steps here.

TODO: Write how to confirm the rollback here: Synced and Healthy on the previous revision, pods on the previous image, health endpoint 200.

## 10. If something fails

TODO: Write the first three things to check here.

TODO: Write what a red test job means here.

TODO: Write what a failed scan means here.
