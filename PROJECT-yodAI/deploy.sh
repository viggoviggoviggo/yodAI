#! /bin/bash

set -euo pipefail

DIR=./k8s

kubectl apply -f $DIR/00-namespace.yaml
./create-registry-secret.sh
kubectl -n yodai create secret generic rabbitmq-credentials \
  --from-env-file=.env \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl -n yodai create configmap app-config \
        --from-literal=RABBIT_HOST=rabbitmq \
        --from-literal=REDIS_HOST=redis

kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl apply -f $DIR/10-redis.yaml
kubectl apply -f $DIR/20-rabbitmq.yaml
kubectl apply -f $DIR/31-app-deployment.yaml     
kubectl apply -f $DIR/41-worker-deployment.yaml  
kubectl apply -f $DIR/50-nginx-configmap.yaml
kubectl apply -f $DIR/51-nginx-deployment.yaml

#ALT: kubectl apply -f /k8s
