import os, sys
import tensorflow as tf
import glob
import shutil, warnings

from tensorflow_model_optimization.quantization.keras import quantize_scope

parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))

def copyInHDD(filename, dest_path, dest_folder):
    if not os.path.isdir(dest_folder):
        os.makedirs(dest_folder)
    shutil.copy(filename, dest_path)

def loadModel(fPaths, keras = False):
   
    if keras:
        model = tf.keras.models.load_model(os.path.join(fPaths, 'PII_Detection_V3.0.0.keras'))
        list_of_files = glob.glob(os.path.join(fPaths, "weights/"+ "*"))
        latest_file = max(list_of_files, key=os.path.getctime)
        model.load_weights(latest_file)
    else:
        try:
            model = tf.keras.models.load_model(os.path.join(fPaths, 'Entire_model/'))
            list_of_files = glob.glob(os.path.join(fPaths, "weights/"+ "*.hdf5"))
            latest_file = max(list_of_files, key=os.path.getctime)
            model.load_weights(latest_file)
        except:
            with quantize_scope():
                print('Quantized Model')
                model = tf.keras.models.load_model(os.path.join(fPaths, 'Entire_model/'))
                list_of_files = glob.glob(os.path.join(fPaths, "weights/"+ "*.hdf5"))
                latest_file = max(list_of_files, key=os.path.getctime)
                model.load_weights(latest_file)
            
    return model


def under_repair(func):
    def wrapper(*args, **kwargs):
        warnings.warn(f"{func.__name__} has a bug and is under repair. Please use it with caution.", UserWarning)
        return func(*args, **kwargs)
    return wrapper
