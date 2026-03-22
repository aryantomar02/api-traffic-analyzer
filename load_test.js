import http from 'k6/http';
import { sleep, check } from 'k6';

export const options = {
    stages: [
        { duration: '10s', target: 20 },   // ramp up
        { duration: '20s', target: 80 },   // sustain load
        { duration: '10s', target: 0 },    // ramp down
    ],
    thresholds: {
        http_req_duration: ['p(95)<500'], // performance condition
        http_req_failed: ['rate<0.05'],   // error rate < 5%
    },
};

export default function () {
    const res = http.get('http://127.0.0.1:8000/test');

    check(res, {
        'status is 200': (r) => r.status === 200,
    });

    sleep(0.1);
}