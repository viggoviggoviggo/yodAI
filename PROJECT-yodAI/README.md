# yodAI - Fortune teller on the cloud

Floating IP: http://129.192.71.104:30078/

## Description

The aim of this project is to implement a cloud-native application. More
specifically, the idea is to create a \"fortune teller\" using
generative AI where a user can ask questions and have the AI give them
predictive answers. An important specification is that the \"fortune
teller\" should look, act and write like Yoda from Star Wars.

<!-- This project is a cloud-native application for a \"fortune teller\" using
generative AI where a user can ask questions and have the AI give them predictive answers. The \"fortune teller\" looks, acts and replies like Yoda from Star Wars. -->

A user can write a question that is placed in a queue, an AI model running on a virtual machine then retrieves this and generates an answer that it sends back.


## Diagram
```mermaid
flowchart LR;
    wg([↑ Scale Up/Down ↓ <br>Workload generator<br> Outside cluster]);
    subgraph k3s[K3s cluster on Openstack];
        nginx[Reverse proxy, nginx<br> Frontend YodAI];
        app[↑ Scale Up/Down ↓ <br>App<br/>Flask]
        rabbit[[RabbitMQ<br> Message bus]]
        wk[↑ Scale Up/Down ↓ <br>worker <br> LLM]
        redis[(Redis)]
    end

    User([User on browser]) --> |HTTP / & /api/| nginx
    wg --> |HTTP /api| nginx
    nginx --> |HTTP /api| app
    app -.->|POST: add job| rabbit
    rabbit -.->|Consume jobs| wk
    wk -->|write result| redis
    app -->|GET: fetch info| redis

```

Figure 1: Solid arrow: sync, dotted arrow: async, cylinder=datastore

## Time plan
![alt text](figures/Timeplan.png) 
Figure 2: Preliminary time plan in the form of a Gantt chart

## Deployment
The following deployment instructions assume that you have a running Kubernetes cluster with a set `KUBECONFIG`. 

There are a few executable shell scripts that can be run to deploy and tear down the project. Before you execute any scripts, however, you need to add GitLab credentials to the file called `create-registry-secret.sh`. The file looks as following:

```bash
#!/bin/bash

kubectl -n yodai create secret docker-registry gitlab-registry-credentials \
	--docker-server=gitlab.control.lth.se:5050 \
	--docker-username=<username> \
	--docker-password=<password>
```

You simply need to add a valid Docker username and password. After this you also need to add an `.env` file. You can do this by creating the file based on `.env.example` where you need to add a username and password. `env.example` looks like this:

```bash
#!/bin/bash

RABBIT_USER=<username>
RABBIT_PASS=<long-random-password>
```

After this has been done you can set the project up on the cloud by writing `./deploy.sh`. When you want to bring it down you type `./teardown.sh` and press enter.

## Passing requirements
**A project plan is written before implementation starts (this hand-in). It includes OpenAPI specifications for each microservice and a high-level architecture diagram that outlines the microservices involved.**

A project plan was turned in before implementation containing all the specified requirements.

**The application runs on a Kubernetes cluster that you have deployed yourself on top of an IaaS.**

Our application runs on a cluster in Openstack that we ourselves deployed, there is 1 bastion and 2 worker nodes like in hand-in 3. This is all done on top of an IaaS as we have access to hardware but configure other things ourselves.

**The application consists of at least three microservices that interact.**

**- At least one microservice uses a message bus for communication, e.g., RabbitMQ or Redis.**

**- One microservice stores data for the lifetime of the application, e.g., Redis. You do not have to set up persistent storage that survives a complete crash.**

Our application has 5 interacting microservices with one that stores data for the lifetime of the application:
- Frontend with NGINX that handles the HTML file and acts as a reverse-proxy to the backend
- App that handles API calls for sending questions and fortunes and getting stats. Communicates with RabbitMQ and Redis too
- Worker that generates AI fortunes based on messages from RabbitMQ that users send in
- RabbitMQ as a message-broker between the app, worker and Redis
- Redis as a database for messages

**The application has both a graphical frontend, i.e., a webpage, and an exposed API according to the OpenAPI specification.**

The application has a graphical frontend and an exposed API.

**There is a workload generator that is external to the Kubernetes cluster. The workload generator has an API, GUI or other means to dynamically change the workload, and it continuously reports uptime (successful requests) and latency.**

There is an external workload generator which has a python tkinter GUI

**All configuration parameters are external to the application and provided using ConfigMaps and Secrets.**

There are ConfigMaps and Secrets that are external to the application. Secrets are used for the GitLab registry credentials and RabbitMQ credentials, ConfigMaps are used for the RabbitMQ host and Redis host.

**The service is brought up and torn down using scripts only (deploy.sh and teardown.sh), i.e., no manual intervention is necessary.**

There are deploy.sh and teardown.sh scripts for bringing up and tearing down the service. The only manual intervention is to have the user input their GitLab and RabbitMQ credentials. There is also a script for rolling out updates with rolling-update.sh.

## The twelve-factor app

1. **Codebase** <br>
We have one single shared code base on gitlab, connected by a CI/CD that builds frontend, app and worker into images.

2. **Dependencies** <br>
All dependencies are handled in each respective Dockerimage used by the CI/CD. 

3. **Config** <br>
Our secrets and credentials are passed through .env (not git tracked), so it's not hardcoded. Exception: create-registry-secret.sh which has two lines of 'from-literal' which uses the private gitlab registry token. This is according to the template given in handin-3B, though. 

4. **Backing services** <br>
Redis (our database) and RabbitMQ (our queue) are run separately as deployments. Only reached by app and worker through hostname and credentials set as environment variables, meaning the 'backing services' can be switched without having to modify the code.. 

5. **Build, release, run** <br>
Build done by CI/CD on push to concerned folders (app,worker,frontend), release done by running rolling-update.sh script with tag from build. Runs on our Kubernetes cluster using pods.  

6. **Processes** <br>
Our app and workers have no state across requests, and all pods except Redis** can be replaced as results are saved in the Redis database. <br>
**Redis exception: According to hand-in 3 we only needed to handle: "stores data for the lifetime of the application", "You do not have to set up persistent storage that survives a complete crash.". <br>

7. **Port binding** <br>
Each services has it's own port listening, like nginx at 80 and flask at 5000, and our frontend at 30078. Exposed inside the cluster run on kubernetes, but accessed externally by applied NodePort.

8. **Concurrency** <br>
We auto-scale the app and worker horizontally during up-time to handle increased workload. 

9. **Disposability** <br>
Since everything is saved through redis the state is not lost. A killed pod brings up another, and can continue from where the last left off (exception Redis pod, see point 6). Uses images, so no downloads are done on the Pod, other than downloading the image itself from gitlab and loading the LLM into RAM from the image on the worker pod for faster execution when up. 
Exception: an already consumed job, but not finished, is lost if the worker is killed before it writes to redis. 

10. **Dev/prod clarity** <br>
We use the same images in both development and production. 

11. **Logs** <br>
Our app and worker prints to stderr and stdout, not to files. We can read these logs with 'kubernetes -n [namespace] logs deployment/[e.g: worker]'

12. **Admin processes** <br>
Made the bare-minimum admin scripts templated by hand-in-3 (deploy, teardown, rollout etc), and added some additional Quality of Life scripts for our own peace of mind. 