from flask import Flask, request, jsonify, render_template
import boto3

app = Flask(__name__)

# ✅ Verified Amazon Linux 2 AMI IDs by region
AMI_MAP = {
    'us-east-1': 'ami-0c94855ba95c71c99',     # N. Virginia
    'us-east-2': 'ami-0c55b159cbfafe1f0',     # Ohio
    'ap-south-1': 'ami-03f4878755434977f'     # Mumbai
}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/launch', methods=['POST'])
def launch_instance():
    data = request.get_json()
    print("Received launch request:", data)

    region = data.get('region')
    instance_type = data.get('instance_type')
    count = int(data.get('count', 1))

    ami_id = AMI_MAP.get(region)
    if not ami_id:
        error_msg = f"No AMI ID configured for region {region}"
        print("Error:", error_msg)
        return jsonify({'error': error_msg}), 400

    ec2 = boto3.client('ec2', region_name=region)
    try:
        response = ec2.run_instances(
            ImageId=ami_id,
            InstanceType=instance_type,
            MinCount=1,
            MaxCount=count
        )
        instance_ids = [inst['InstanceId'] for inst in response['Instances']]
        print("Launched instances:", instance_ids)
        return jsonify({'instance_ids': instance_ids})
    except Exception as e:
        error_msg = f"Error launching instance: {str(e)}"
        print(error_msg)
        return jsonify({'error': error_msg}), 500

@app.route('/terminate', methods=['POST'])
def terminate_instance():
    data = request.get_json()
    print("Received terminate request:", data)

    region = data.get('region')
    instance_id = data.get('instance_id')

    ec2 = boto3.client('ec2', region_name=region)
    try:
        ec2.terminate_instances(InstanceIds=[instance_id])
        print(f"Terminated instance: {instance_id}")
        return jsonify({'status': f'Instance {instance_id} terminated'})
    except Exception as e:
        error_msg = f"Error terminating instance: {str(e)}"
        print(error_msg)
        return jsonify({'error': error_msg}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
