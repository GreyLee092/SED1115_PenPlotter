import math

#imports function to read calibrated servo angle table
from Calibrated_Value_Finder import bound_searcher
#translate function to turn degrees into duty values
from Servo_Angle_Translator import translate

#function to initiate calculations
def calculation(x_coor, y_coor):
    #calls function to determine the vector length
    vector = hypotenuse_length(x_coor, y_coor)
    #print(f"length of vector: {vector}")
    #checks if point is out of range of the arm
    if vector > 300.0:
        return None, None
    else:
        # calls function to determine the inner arm angles from the vector
        angle_shoulder, angle_elbow = angles((vector/2))
        #adds orientation of arm relative to horizon
        horz_ang = horizon_angle(y_coor, vector)
        #print(f"horizon angle: {horz_ang}")
        angle_shoulder += horz_ang
        #print(f"horizon angle = {horizon_angle(y_coor, vector)})")
        #returns angles in degrees
        return angle_shoulder, angle_elbow

#function to get the hypotenuse of the armature triangle
def hypotenuse_length(x, y):
    #shoulder root x position
    origin_x = -50
    #shoulder root y position
    origin_y = 139.5
    #returns length of vector
    return math.sqrt(math.pow(x - origin_x, 2) + math.pow(y - origin_y, 2))

#function gets angle between arm and horizontal axis
def horizon_angle(y, hypotenuse):
    #shoulder root y position
    origin_y = 139.5
    #gets the difference in height of the shoulder and point
    opposite = origin_y - y
    #returns the angle shoulder needs to be relative to horizontal
    return math.degrees(math.asin(opposite / hypotenuse))

#function to get the inner angles of the armature triangle
def angles(adjacent):
    #length of the arm is known
    hypotenuse = 150
    #arcsine to find the angle using the hypotenuse and adjacent lengths
    angle_a = math.degrees(math.acos(adjacent / hypotenuse))
    #180˚ - other angles to get the unknown angle
    angle_b = 180 - (2 * angle_a)
    #returns angles
    return angle_a, angle_b

#interpolation of values from table
def servo_interpolation(angle, ubt, ubr, lbt, lbr):
    #defines variables, target is the bound in increments of 10
    upper_bound_target = ubt
    #real is the value measured during calibration
    upper_bound_real =  ubr
    lower_bound_target = lbt
    lower_bound_real =  lbr
    #print(f"upper bound target: {upper_bound_target}\n lower bound target: {lower_bound_target}\n"
          #f"upper bound real: {upper_bound_real}\n lower bound real: {lower_bound_real}\n")
    #finds slope
    slope = ((upper_bound_real - lower_bound_real) /
             (upper_bound_target - lower_bound_target))
    #y intercept
    y_intercept = upper_bound_real - (slope * upper_bound_target)
    #returns calibration value for inputted angle
    return slope * angle + y_intercept

#main function, called by Potentiometer_Inputs
def main(x_pos, y_pos):
    #calls function to calculate servo angles
    shoulder_angle, elbow_angle = calculation(x_pos, y_pos)
    #prints angles arm is positioned
    print(f"shoulder angle: {shoulder_angle}")
    print(f"elbow angle: {elbow_angle}\n")
    #if angles are within the servo bounds, action is executed
    if shoulder_angle is not None and elbow_angle is not None:
        #calls function to read csv getting calibration values for the shoulder servo
        hi_bound, hi_value, lo_bound, lo_value = bound_searcher(shoulder_angle,
                                                    "Shoulder_Servo_Recalibrated_Values.csv")
        #calls function to read csv getting calibration values for the elbow servo
        top_bound, top_value, bot_bound, bot_value = bound_searcher(elbow_angle,
                                                    "Elbow_Servo_Recalibrated_Values2.csv")
        #runs interpolation function for shoulder angle then translates shoulder servo
        #only if interpolation values are found
        if None not in [hi_bound, hi_value, lo_bound, lo_value, top_bound, top_value, bot_bound, bot_value]:
            shoulder_motion = translate(servo_interpolation(shoulder_angle, hi_bound, hi_value, lo_bound, lo_value))
            # runs interpolation function for elbow angle then translates elbow servo
            elbow_motion = translate(servo_interpolation(elbow_angle, top_bound, top_value, bot_bound, bot_value))
            #returns duty cycle values to move servos
            return shoulder_motion, elbow_motion
        #otherwise arm won't move
        else:
            return None, None
    #otherwise arm won't move
    else:
        return None, None



