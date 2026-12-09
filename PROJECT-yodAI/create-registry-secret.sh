#!/bin/bash

kubectl -n yodai create secret docker-registry gitlab-registry-credentials \
	--docker-server=gitlab.control.lth.se:5050 \
	--docker-username=<username> \
	--docker-password=<password>

