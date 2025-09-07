#locust -f locustfile.py --master &
#locust -f locustfile.py --worker --master-host=127.0.0.1 &
#locust -f locustfile.py --worker --master-host=127.0.0.1 &
#locust -f locustfile.py --worker --master-host=127.0.0.1 &
#locust -f locustfile.py --worker --master-host=127.0.0.1 &

#!/bin/bash

SCRIP_VERSION=0.0.1
LOCUST_FILE=locustfile.py
MASTER_HOST=127.0.0.1

echo $SCRIP_VERSION

locust -f $LOCUST_FILE --master &
MASTER_PID=$!

for i in {1..20}; do
	  locust -f $LOCUST_FILE --worker --master-host=$MASTER_HOST &
  done

  trap 'kill $(jobs -p)' SIGINT SIGTERM EXIT

  wait $MASTER_PID
