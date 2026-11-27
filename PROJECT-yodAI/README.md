# yodAI - Fortune teller

## Description

The aim of this project is to implement a cloud-native application. More
specifically, the idea is to create a \"fortune teller\" using
generative AI where a user can ask questions and have the AI give them
predictive answers. An important specification is that the \"fortune
teller\" should look, act and write like Yoda from Star Wars.


## Diagram
```mermaid
flowchart LR;
    wg([Workload generator<br> Outside cluster]);
    llm[LLM API<br> Outside cluster];
    subgraph k3s[K3s cluster on Openstack];
        ing[Ingress];
        frontend[Frontend<br/>nginx with Yoda]
        app[App<br/>Flask]
        rabbit[[RabbitMQ<br> Message bus]]
        wk[worker]
        redis[(Redis)]
    end

    User([User on browser]) --> |HTTP| ing
    wg --> |HTTP| ing
    ing --> |HTTP /| frontend
    ing --> |HTTP /api| app
    app -.->|POST: add job| rabbit
    rabbit <-.->|Consume jobs| wk
    wk -->|write result| redis
    app -->|GET: fetch info| redis
    wk <-->|HTTPS:request<br> HTTPS:response| llm

```
Solid arrow: sync, dotted arrow: async, cylinder=datastore