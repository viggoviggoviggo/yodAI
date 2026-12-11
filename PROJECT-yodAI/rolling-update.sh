#! /bin/bash

#safety
if [ "$#" -ne 3 ] || [ "$1" == "help" ] || [ "$1" == "h" ]; then
	echo "Usage: bash rolling-update.sh <app-tag> <worker-tag> <frontend-tag>"
	echo -e "Use 8char short SHA commit of image.\n\t Run 'bash check_sha.sh'"
	echo -e "\nAlternative: bash rollingupdate.sh undo\t\t <<Will undo previous rollout"
	exit 1
fi

if [ "$1" == "undo" ]; then
	kubectl rollout undo
	exit 1
fi 
echo "Pls no happen"


#Note: we push to /frontend registry, but the actual deployment name is nginx
REGISTRY=gitlab.control.lth.se:5050/regler/frtn90/2026/agroup69
kubectl -n yodai set image deployment/app "*=$REGISTRY/app:$1"
kubectl -n yodai set image deployment/worker "*=$REGISTRY/worker:$2"
kubectl -n yodai set image deployment/nginx "*=$REGISTRY/frontend:$3"


kubectl -n yodai rollout status deployment/app
kubectl -n yodai rollout status deployment/worker
kubectl -n yodai rollout status deployment/nginx   






