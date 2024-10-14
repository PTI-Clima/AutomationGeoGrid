# R DevContainer
Docker File with R ready to use as DevContainer.

run 
```
docker build . -t lcsc-r[:version] \
 --build-arg VARIANT=... \
 --build-arg BASE_IMAGE=... \
 --build-arg HDF5_BRANCH=... \
 --build-arg NCARTIFACTGENERATOR_BRANCH=...
```

* .VARIANT. Version of R
* .BASE_IMAGE. see  `ghcr.io/rocker-org/devcontainer/` for options
* .HDF5_BRANCH. Branch of `github::lcsc/hdf5r` to install
* .NCARTIFACTGENERATOR_BRANCH. Branch of `github::lcsc/ncartifactgenerator` to Install

Ejemplo de valores por defecto

```
docker build . -t lcsc-r-dataflow

# Or 
docker build . -t lcsc-r-dataflow:latest \
 --build-arg VARIANT=4.3 \
 --build-arg BASE_IMAGE=tidyverse \
 --build-arg HDF5_BRANCH=chunk_functions \
 --build-arg NCARTIFACTGENERATOR_BRANCH=master

```

## DevContainer
To use as DevContainer on VS Code create a file `.devcontainer/devcontainer.json` with the next contents
```
// For format details, see https://aka.ms/devcontainer.json. For config options, see the
// README at: https://github.com/rocker-org/devcontainer-templates/tree/main/src/r-ver
{
	"name": "R LCSC",
	// Or use a Dockerfile or Docker Compose file. More info: https://containers.dev/guide/dockerfile
	"image": "lcsc-r:latest",
	"features": {
		"ghcr.io/rocker-org/devcontainer-features/apt-packages:1": {
			"packages":""
		},
		"ghcr.io/rocker-org/devcontainer-features/r-packages:1": {
			"packages": ""
		}, 
		"ghcr.io/rocker-org/devcontainer-features/rstudio-server": {}
	},

	"postCreateCommand": {
        "rstudio-start": "rserver"
    },
	// Use 'forwardPorts' to make a list of ports inside the container available locally.
	"forwardPorts": [8787]

	// Use 'postCreateCommand' to run commands after the container is created.
	// "postCreateCommand": "R -q -e 'renv::install()'",

	// Configure tool-specific properties.
	// "customizations": {},

	// Uncomment to connect as root instead. More info: https://aka.ms/dev-containers-non-root.
	// "remoteUser": "root"
}
```