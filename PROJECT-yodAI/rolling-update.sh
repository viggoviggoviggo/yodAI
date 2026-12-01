#! /bin/bash
#TODO WHEN WE STRUCTURE THE PROJECT MORE CONCRETELY
kubectl -n yodai set image deployment/app app=$1 #Change command