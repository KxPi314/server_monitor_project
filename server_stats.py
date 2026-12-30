import psutil
import datetime
import GPUtil
import pprint
from collections import deque
import threading
import time


cpu_history = deque(maxlen=60)
cpu_cores_data = []
gpu_vram_history = deque(maxlen=60)
gpu_temp_history = deque(maxlen=60)
RUN_UPDATES = True


def bytes_to_gb(bytes):
  return round(bytes/1024**3, 1)


def update_history():
  #for simplicity i fetch data for only one card
  while RUN_UPDATES:
    gpu = GPUtil.getGPUs()[0]
    gpu_vram_history.append(round(gpu.memoryUtil*100, 1))
    gpu_temp_history.append(gpu.temperature)
    global cpu_cores_data
    cpu_cores_data = psutil.cpu_percent(interval=2, percpu=True)
    cpu_history.append(sum(cpu_cores_data)/len(cpu_cores_data))

def gpu_data():
  gpus = []
  for gpu in GPUtil.getGPUs():
    gpus.append({
    "NAME" : gpu.name,
    "VRAM" : list(gpu_vram_history),
    "TEMP" : list(gpu_temp_history)
    })
  return gpus


def cpu_data():
  return {
    "CORES" : cpu_cores_data,
    "USAGE" : list(cpu_history)
  } 


def runtime()-> str:
  time_delta = datetime.datetime.now() - datetime.datetime.fromtimestamp(psutil.boot_time())
  days = time_delta.days
  hours, rest = divmod(time_delta.seconds, 3600)
  minutes, rest = divmod(rest, 60)
  return f"{days}d : {hours:02d}h : {minutes:02d}m : {rest:02d}s"


def ram_data():
  data = psutil.virtual_memory()
  return {
    "TOTAL" : bytes_to_gb(data.total),
    "AVAILABLE" : bytes_to_gb(data.available),
    "PERCENT" : data.percent
  }


def disks_data():
  partitions = psutil.disk_partitions()
  disks = []
  for disc in partitions:
    disks.append({
      "NAME" : disc.mountpoint,
      "TOTAL" : bytes_to_gb(psutil.disk_usage(disc.mountpoint).total),
      "FREE" : bytes_to_gb(psutil.disk_usage(disc.mountpoint).free),
      "PERCENT" : psutil.disk_usage(disc.mountpoint).percent
    })
  return disks

def get_sys_data() -> dict:
  return {
    "GPU" : gpu_data(),
    "CPU" : cpu_data(),
    "RAM" : ram_data(),
    "DISKS" : disks_data(),
    "RUNTIME" : runtime()
  }

if __name__ == '__main__':
  pprint.pprint(get_sys_data())
  threading.Thread(target=update_history).start()
  time.sleep(10)
  pprint.pprint(get_sys_data())
  RUN_UPDATES = False