import rospy

from std_msgs.msg import Header, Float32MultiArray
from drive_msgs.msg import *



class ROSHandler():
    def __init__(self, TH):
        
        rospy.init_node('transmitter', anonymous=False)
        self.decode_handler0 = TH.decode_handler0
        self.decode_handler1 = TH.decode_handler1
        self.decode_handler2 = TH.decode_handler2
        self.encode_handler = TH.encode_handler
        self.ADAS_DRV = TH.ADAS_DRV
        self.set_protocol()
        self.set_messages()

        self.alive_cnt = -1

    def set_protocol(self):
        self.can_output_pub = rospy.Publisher('/CANOutput', CANOutput, queue_size=1)
        rospy.Subscriber('/CANInput', CANInput, self.can_input_cb)
        self.ccan_output_pub = rospy.Publisher('/CCANOutput', CCANOutput, queue_size=1)
        self.adas_drv_pub = rospy.Publisher('/ADAS_DRV', Float32MultiArray,queue_size=1)


    def set_messages(self):
        self.can_output = CANOutput()
        for values in self.decode_handler0.values():
            for key, value in values.items():
                getattr(self.can_output, key).data = value

        self.can_input = CANInput()
        for values in self.encode_handler.values():
            for key, value in values.items():
                getattr(self.can_input, key).data = value
        
        self.ccan_output = CCANOutput()
        for values in self.decode_handler1.values():
            for key, value in values.items():
                getattr(self.ccan_output, key).data = value

    def update_can_output(self, message_dict):
        for key, value in message_dict.items():
            getattr(self.can_output, key).data = str(value)
    
    def update_ccan_output(self, message_dict):
        for key, value in message_dict.items():
            getattr(self.ccan_output, key).data = str(value)
    
    def update_can_inputs(self):
        self.update_alive_cnt()
        dicts = []
        for values in self.encode_handler.values():
            for key in values.keys():
                if key == 'Aliv_Cnt':
                    values[key] = self.alive_cnt
                else:
                    values[key]=getattr(self.can_input, key).data
            dicts.append(values)
        return dicts

    def update_alive_cnt(self):
        self.alive_cnt += 1
        if self.alive_cnt >= 256:
            self.alive_cnt = 0

    def send_can_output(self):
        self.can_output.header = Header()
        self.can_output.header.stamp = rospy.Time.now()
        self.can_output_pub.publish(self.can_output)
    
    def send_ccan_output(self):
        self.ccan_output_pub.publish(self.ccan_output)
    
    def send_adas_output(self):
        self.adas_drv_pub.publish(Float32MultiArray(data=list(map(float, self.ADAS_DRV.values()))))


    def can_input_cb(self, msg):
        self.can_input = msg