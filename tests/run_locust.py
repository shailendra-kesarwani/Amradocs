import os, time

os.system('start /B locust -f locustfile.py --host 127.0.0.1 --master &')
    
time.sleep(5)

no_of_subprocess = 8
for i in range(no_of_subprocess):
    os.system('start /B locust -f locustfile.py --worker --master-host=127.0.0.1 &')
