#! /bin/bash

#set -euo pipefail

DIR=./k8s

kubectl apply -f $DIR/00-namespace.yaml
kubectl apply -f $DIR/10-redis.yaml
kubectl apply -f $DIR/20-rabbitmq.yaml
kubectl apply -f $DIR/31-app-deployment.yaml     
kubectl apply -f $DIR/41-classifier-deployment.yaml  
kubectl apply -f $DIR/50-nginx-configmap.yaml
kubectl apply -f $DIR/51-nginx-deployment.yaml

#ALT: kubectl apply -f /k8s