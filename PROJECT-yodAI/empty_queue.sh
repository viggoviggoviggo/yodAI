kubectl -n yodai exec deploy/rabbitmq -- rabbitmqctl purge_queue jobs
kubectl -n yodai exec deploy/rabbitmq -- rabbitmqctl list_queues name messages messages_ready messages_unacknowledged consumers
