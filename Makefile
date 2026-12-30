.PHONY: all cloudimg pool keys terraform ansible app clean

all: cloudimg pool keys terraform ansible app

cloudimg:
	./Scripts/DownloadCloudImg.sh
	./Scripts/ResizeCloudImg.sh

pool:
	./Scripts/CreatePool.sh

keys:
	./Scripts/GenerateKeys.sh

terraform:
	./Scripts/TerraformInit.sh
	./Scripts/TerraformApply.sh

ansible:
	./Scripts/GenerateInventoryHosts.sh
	./Scripts/PlayThePlaybook.sh

app:
	./Scripts/DeployApplication.sh

clean:
	./Scripts/KillVMs.sh
	./Scripts/KillNet.sh
	./Scripts/KillPool.sh
	./Scripts/DeleteKeys.sh
	./Scripts/TerraformCleanUp.sh
