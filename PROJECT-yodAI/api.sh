if [ "$1" == "post" ]; then
	curl -si -XPOST http://129.192.71.104:30078/api/submit -H 'Content-Type: application/json' -d '{"message":"$2"}'
elif [ "$1" == "del" ]; then
	curl -si -XDELETE http://129.192.71.104:30078/api/prophecy/"$2"
elif [ "$1" == "stats" ]; then
	curl -si -XGET http://129.192.71.104:30078/api/stats
elif [ "$1" == "get" ]; then
	curl -si -XGET http://129.192.71.104:30078/api/prophecy/"$2"
else
	echo "Incorrect usage; examples:"
	echo "bash api.sh post <string>"
	echo "bash api.sh del <uuid>"
	echo "bash api.sh stats"
	echo "bash api.sh get <uuid>"
fi
