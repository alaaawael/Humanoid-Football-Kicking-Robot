clc;
clear;
close all;

% Link lengths
L1 = 10;
L2 = 8;

% Ball target position
x_target = 13.5;
y_target = 6;

figure;

for t = 1:100

    % Move target slightly
    x = 11 + 1.5*sin(t/3);
    y = y_target;

    % Inverse Kinematics
    D = (x^2 + y^2 - L1^2 - L2^2) / (2*L1*L2);

    theta2 = atan2(sqrt(1 - D^2), D);

    theta1 = atan2(y, x) - ...
        atan2(L2*sin(theta2), ...
        L1 + L2*cos(theta2));

    % Joint positions
    x0 = 0;
    y0 = 0;

    x1 = L1*cos(theta1);
    y1 = L1*sin(theta1);

    x2 = x1 + L2*cos(theta1 + theta2);
    y2 = y1 + L2*sin(theta1 + theta2);

    clf;

    % Draw leg
    plot([x0 x1], [y0 y1], ...
        'b', 'LineWidth', 4);

    hold on;

    plot([x1 x2], [y1 y2], ...
        'r', 'LineWidth', 4);

    % Draw foot
    plot(x2, y2, ...
        'ko', ...
        'MarkerSize', 10, ...
        'MarkerFaceColor', 'k');

    % Draw ball
    plot(x_target, y_target, ...
        'go', ...
        'MarkerSize', 13, ...
        'MarkerFaceColor', 'g');

    % Labels
    title('Humanoid Robot Kicking Motion');

    xlabel('X Position');
    ylabel('Y Position');

    grid on;
    axis equal;

    axis([-5 20 -5 20]);

    legend('Thigh', 'Shin', ...
        'Foot', 'Ball');

    pause(0.03);

end