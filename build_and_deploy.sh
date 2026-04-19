mkdir -p ./dist
set -e 
version=$1
pip install --upgrade keyrings.alt
pip install twine keyrings.google-artifactregistry-auth
pip install --upgrade build
python -m build
if [ "$GITHUB_WORKFLOW" == "Publish Dispatch" ] && [ -n "$version" ]; then
    # comment the 'gh release create' step out if you are running this manually
    gh release create v${version} --generate-notes 
    python -m twine upload --repository-url https://us-python.pkg.dev/tausight-terraform/tau-ml dist/* --verbose
fi
