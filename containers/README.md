# containers

Recipes for container images of this project's environment (lesson 08):

- `Dockerfile`: builds an image whose software comes from `pixi.lock`, so
  the container and your laptop cannot drift apart.
- `apptainer.def`: the same for HPC clusters that use Apptainer.

Build the image from the project folder (a few minutes; `linux/amd64`
because the lock file has Linux packages for Intel/AMD processors only):

    docker build --platform linux/amd64 -f containers/Dockerfile \
      --build-arg ENV_NAME=default -t dental-admission-ml:0.1.0 .

Run the workflow in it, with the project mounted at `/work`:

    docker run --rm --platform linux/amd64 -v "$PWD":/work -w /work \
      dental-admission-ml:0.1.0 snakemake --cores 4

Results of single splits can differ from those on another processor; see
`docs/decisions.md`.
Image built on 2026-12-07: `sha256:79c3cdf7be5b6b603f58f37272da3d6f1bb784ae08b365723336980718f73516`.
