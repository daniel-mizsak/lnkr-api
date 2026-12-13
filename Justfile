set shell := ["bash", "-uc"]

@_:
    just --list --unsorted

[group("lifecycle")]
clean:
    rm -rf \
        .ansible \
        .artifacts \
        .cache \
        .coverage \
        .pytest_cache \
        .ruff_cache \
        coverage.xml \
        htmlcov \
        megalinter-reports \
        .venv
    find . -type f -name ".DS_Store" -delete
    find . -type d -name "__pycache__" -exec rm -r {} +

[group("lifecycle")]
install *args:
    uv sync --all-groups {{ args }}

[group("lifecycle")]
upgrade:
    just install --upgrade

[group("lifecycle")]
[working-directory("./deployment/ansible")]
upgrade-ansible:
    uv run ansible-galaxy collection install --requirements-file requirements.yml --upgrade

[group("lifecycle")]
geoip-update:
    GEOIP_ACCOUNT_ID="op://Development/lnkr/geoip/GEOIP_ACCOUNT_ID" \
    GEOIP_LICENSE_KEY="op://Development/lnkr/geoip/GEOIP_LICENSE_KEY" \
    op run --no-masking -- ./deployment/ansible/files/geoip/update-geoip-database.sh

[group("lifecycle")]
fresh: clean install

[group("qa")]
lint:
    uv run ruff check
    uv run ruff format --diff

[group("qa")]
type:
    uv run ty check

[group("qa")]
test *args:
    source ./deployment/env/.env.common && \
    source ./deployment/env/.env.development && \
    uv run pytest {{ args }}

[group("qa")]
coverage:
    source ./deployment/env/.env.common && \
    source ./deployment/env/.env.development && \
    uv run coverage run --module pytest
    uv run coverage report --include='tests/*' --fail-under=100 --show-missing
    uv run coverage report --include='src/lnkr/*' --show-missing
    uv run coverage xml --include='src/lnkr/*'
    uv run coverage html --include='src/lnkr/*'

[group("qa")]
check-all: lint type coverage

[group("qa-extra")]
megalinter:
    just clean
    trap 'just install' EXIT; npx mega-linter-runner --flavor cupcake --env "MEGALINTER_CONFIG=.github/linters/.megalinter.yml"

[group("qa-extra")]
prek:
    uv run prek run --all-files

[group("database")]
[working-directory("./deployment")]
database-migration message:
    source ./env/.env.common && \
    source ./env/.env.development && \
    docker compose --file compose.development.yml up postgres --detach --wait && \
    docker compose --file compose.development.yml run --no-deps --build --rm lnkr-api \
        sh -c " \
            uv sync --locked --group lint && \
            uv run alembic upgrade head && \
            uv run alembic revision --autogenerate -m '{{ message }}' \
        " ; \
    docker compose --file compose.development.yml down --volumes

[group("deploy")]
[working-directory("./deployment")]
deploy-development up="up":
    source ./env/.env.common && \
    source ./env/.env.development && \
    docker compose --file compose.development.yml {{ up }} \
    {{ if up == "up" { " --build --watch" } else { "" } }} \
    {{ if up == "down" { " --volumes" } else { "" } }}

[group("deploy")]
[working-directory("./deployment/pulumi")]
pulumi-staging-stack-init:
    uv run pulumi stack init Staging

[group("deploy")]
[working-directory("./deployment/pulumi")]
pulumi-staging *args="up":
    source ../env/.env.backup && \
    source ../env/.env.pulumi && \
    CLOUDFLARE_BUCKET_NAME="${CLOUDFLARE_BUCKET_NAME_STAGING}" \
    op run --no-masking -- uv run pulumi {{ args }} --stack Staging

[group("deploy")]
[working-directory("./deployment/pulumi")]
pulumi-production-stack-init:
    uv run pulumi stack init Production

[group("deploy")]
[working-directory("./deployment/pulumi")]
pulumi-production *args="up":
    source ../env/.env.backup && \
    source ../env/.env.pulumi && \
    CLOUDFLARE_BUCKET_NAME="${CLOUDFLARE_BUCKET_NAME_PRODUCTION}" \
    op run --no-masking -- uv run pulumi {{ args }} --stack Production

[confirm("Publish staging image? It assumes current branch has been pushed to GitHub.(y/N)")]
[group("deploy")]
publish-staging branch=`git symbolic-ref --short HEAD`:
    run_id=$(gh api --method POST 'repos/{owner}/{repo}/actions/workflows/cd.yml/dispatches' \
        --raw-field {{ quote('ref=' + branch) }} \
        --field return_run_details=true \
        --jq '.workflow_run_id') && \
    gh run watch "${run_id}" --exit-status && \
    image_sha=$(gh run view "${run_id}" --json headSha --jq '.headSha') && \
    printf 'Successfully published: ghcr.io/daniel-mizsak/lnkr-api:sha-%s\n' "$image_sha"

[confirm("Deploy to staging? (y/N)")]
[group("deploy")]
[working-directory("./deployment/ansible")]
deploy-staging version:
    source ../env/.env.common && \
    source ../env/.env.backup && \
    op run --env-file="../env/.env.staging" --no-masking -- \
        uv run ansible-playbook playbook.yml --extra-vars deployment_target=staging \
        --extra-vars {{ quote('application_image_version=' + version) }}

[confirm("Deploy to production? (y/N)")]
[group("deploy")]
[working-directory("./deployment/ansible")]
deploy-production version:
    source ../env/.env.common && \
    source ../env/.env.backup && \
    op run --env-file="../env/.env.production" --no-masking -- \
        uv run ansible-playbook playbook.yml --extra-vars deployment_target=production \
        --extra-vars {{ quote('application_image_version=' + version) }}
